---
title: "ШІ-бот з окремими темами для розмов"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

З [Bot API 9.3](https://core.telegram.org/bots/api-changelog#december-31-2025) і [9.4](https://core.telegram.org/bots/api-changelog#february-9-2026) у приватних чатах із ботами з’явилися теми. За допомогою aiogram 3.25.0 збережемо в кожній темі окрему розмову з локальною мовною моделлю й виводитимемо відповідь поступово.

<!-- more -->

Це скорочений опис проєкту. Проміжні версії файлів є в [російському оригіналі](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/). У [каталозі проєкту](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm) знайдете початкову й готову версії бота.

## Можливості й обмеження {: id="limits" }

Запустимо [Qwen2.5-7B-Instruct](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF) локально. Моделі потрібно близько 7–8 ГБ оперативної пам’яті. Для експерименту підійде домашній комп’ютер або недорогий VPS. Ось характеристики сервера автора.

```plain
OS: Debian GNU/Linux 12 (bookworm) x86_64
Kernel: 6.1.0-17-amd64
CPU: Intel Xeon E3-1231 v3 (8) @ 3.800GHz
GPU: 02:00.0 Matrox Electronics Systems Ltd. MGA G200e [Pilot] ServerEngines
Memory: 9976MiB / 31825MiB
```

Історію розмов зберігатимемо в оперативній пам’яті, щоб зосередитися на роботі з Telegram. Після перезапуску бота повідомлення зникнуть. Якщо історію потрібно зберегти, скористайтеся PostgreSQL або Redis.

Починаючи з Bot API 9.4, у приватному чаті з ботом є два способи керувати темами.

1. Для кожного повідомлення поза темою Telegram автоматично створює тему й переносить туди повідомлення.
2. Темами керує бот. Користувач не може самостійно створювати або видаляти їх.

![Можливості й обмеження](../images/project_threads_llm/schema1.png)

Перший варіант нагадує ChatGPT. Кожна розмова має власну тему, але команди для зміни налаштувань теж потрапляють у теми. Налаштування можна винести у вебзастосунок.

Виберемо другий варіант. За командою бот створить окрему тему для розмови з моделлю, а в General (ідентифікатор `0`) залишаться налаштування й службові повідомлення. Є одна незручність. Щоб перейти в нову тему, користувачеві доведеться натиснути на неї.

Почніть із каталогу `initial_version`. Там уже є роутер, налаштування та журналювання. Скопіюйте `settings.example.toml` у `settings.toml` і вкажіть токен бота. Не публікуйте цей файл.

## Як увімкнути теми {: id="enable" }

Відкрийте **мінізастосунок @BotFather**, виберіть бота й перейдіть до **Bot Settings → Threads Settings**. Увімкніть **Threaded Mode**. Щоб темами керував бот, увімкніть **Disallow users to create new threads**. На знімках **Sidebar Mode** вимкнено.

![BotFather · Threads Settings](../images/project_threads_llm/threads_settings.png)

!!! warning "Покупки в режимі Threaded Mode"
    На час написання статті BotFather попереджав про додаткову комісію 15% за покупки в цьому режимі. Якщо в боті немає покупок за Telegram Stars, додаткової плати немає. Перед підключенням платежів звірте умови за посиланням під перемикачами.

## Запит до моделі {: id="llm" }

Завантажте GGUF-файл Q4_K_M з [Hugging Face](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF/tree/main) і збережіть його як `models/qwen2.5-7b-instruct-q4_k_m.gguf`. Додайте сервіс llama.cpp і вкажіть, що `bot` залежить від нього. У прикладі автоматичний перезапуск вимкнено. Для постійної роботи можна вибрати `unless-stopped`.

```yaml title="docker-compose.yml"
name: "llm-in-telegram"

services:
  llm:
    image: ghcr.io/ggml-org/llama.cpp:server
    command: >
      --model /models/qwen2.5-7b-instruct-q4_k_m.gguf --ctx-size 4096 --threads 4 --n-gpu-layers 0 --port 8080 --host 0.0.0.0
    volumes:
      - ./models:/models
    ports:
      - "127.0.0.1:8080:8080"
    restart: "no"

  bot:
    build:
      context: .
      dockerfile: ./Dockerfile
    volumes:
      - ./settings.toml:/app/settings.toml:ro
    depends_on:
      - llm
    restart: "no"
```

Створіть клієнт для запитів до моделі. Спершу дочекаємося повної відповіді й візьмемо текст першого варіанта.

```python title="src/bot/llm.py"
import httpx


class LLMClient:
    def __init__(
            self,
            http_client: httpx.AsyncClient,
            llm_url: str,
    ):
        self.http_client = http_client
        self.llm_url = llm_url

    async def generate_response(
            self,
            model: str,
            messages: list[dict],
            temperature: float = 0.7,
    ) -> str:
        payload = {
            "model": model,
            "stream": False,
            "messages": messages,
            "temperature": temperature,
        }

        response = await self.http_client.post(self.llm_url, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
```

Додайте клас `LLMConfig` і поле `llm`. Решту класу `Settings`, зокрема завантаження налаштувань із TOML, залиште без змін.

```python title="src/bot/config_reader.py"

class LLMConfig(BaseModel):
    url: str

class Settings(BaseSettings):
    bot: BotConfig
    logs: LogConfig
    llm: LLMConfig
```

Створимо один HTTP-клієнт на весь час роботи бота. Диспетчер передасть обидва клієнти обробникам за іменами параметрів і закриє HTTP-клієнт під час завершення роботи.

```python title="src/bot/__main__.py"
import asyncio

import httpx
import structlog
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from structlog.typing import FilteringBoundLogger

from .config_reader import Settings
from .handlers import get_routers
from .logs import get_structlog_config
from .llm import LLMClient


logger: FilteringBoundLogger = structlog.get_logger()


async def shutdown(dispatcher: Dispatcher) -> None:
    await dispatcher["http_client"].aclose()


async def main():
    settings = Settings()
    structlog.configure(**get_structlog_config(settings.logs))

    bot = Bot(token=settings.bot.token.get_secret_value())
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(*get_routers())
    dp.shutdown.register(shutdown)

    http_client = httpx.AsyncClient(timeout=None)
    llm_client = LLMClient(http_client, settings.llm.url)
    dp.workflow_data.update(
        http_client=http_client,
        llm_client=llm_client,
    )

    await logger.ainfo("Starting bot...")
    await dp.start_polling(bot)


asyncio.run(main())
```

Додайте цей розділ до `settings.toml`. У мережі Compose сервіс моделі доступний за іменем `llm`.

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

Замініть заглушку для `/start` обробником із наперед заданим запитанням. Так можна перевірити весь шлях повідомлення ще до того, як ми додамо історію.

```python title="src/bot/handlers/start.py"
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from ..llm import LLMClient

router = Router()


@router.message(CommandStart())
async def cmd_start(
        message: Message,
        llm_client: LLMClient,
):
    messages = [
        {
            "role": "system",
            "content": "Ти помічник. Допомагай користувачам розв’язувати різні завдання."
        },
        {
            "role": "user",
            "content": "Хто ти?"
        }
    ]
    response_text: str = await llm_client.generate_response(
        model="local",
        messages=messages,
        temperature=0.7,
    )
    await message.answer(response_text)
```

Що відбувається під час наступного запиту?

* **Історія.** Цей API не зберігає стану розмови. Ми надіслали два повідомлення й отримали третє. Щоб продовжити розмову, передайте всі три разом із новим запитанням. Перед кожним запитом історію можна редагувати.
* **Ролі.** `user` ставить запитання, а `assistant` відповідає. Повідомлення `system` задає контекст і завдання. Наприклад, додайте до нього `{{%DATE%}}` і перед кожним запитом підставляйте поточну дату.
* **Температура.** Нижчі значення роблять відповіді передбачуванішими. Для завдань із чіткими правилами спробуйте нижчу температуру, для рольових ігор вищу. Нуль зменшує розкид, але не гарантує однакових відповідей на всіх системах. Почнімо з `0.7` і звірмося з рекомендаціями розробників моделі.

Більше про мовні моделі можна дізнатися з [відеолекції](https://youtu.be/LPZh9BOjkQs).

Виконайте `docker compose up --build`. Дочекайтеся запуску опитування Telegram і завантаження моделі в llama.cpp. Надішліть `/start`. Відповідь може відрізнятися від тієї, що на знімку.

![Відповідь моделі на /start](../images/project_threads_llm/llm_response_simple.png)

## Потокове виведення тексту {: id="streaming" }

Читайте рядки `data:` до сигналу `[DONE]`. Дописуйте текст із `choices[0].delta.content` у буфер. Раз на 0,7 секунди надсилайте весь буфер із незмінними `draft_id` і `message_thread_id`. Якщо виникне `TelegramRetryAfter`, зачекайте `retry_after` секунд. Обмежте текст 4096 символами й наприкінці надішліть постійну відповідь, бо чернетка зникне.

```python
import json
from typing import AsyncIterator

import httpx


class LLMClient:
    def __init__(
            self,
            http_client: httpx.AsyncClient,
            llm_url: str,
    ):
        self.http_client = http_client
        self.llm_url = llm_url

    async def generate_response(
            self,
            messages: list[dict],
            stream: bool = False,
            temperature: float = 0.7,
            model: str = "local",
    ) -> str | AsyncIterator[str]:
        payload = {
            "model": model,
            "stream": stream,
            "messages": messages,
            "temperature": temperature,
        }

        if stream:
            return self._stream_response(payload)
        else:
            return await self._simple_response(payload)

    async def _stream_response(
            self,
            payload: dict,
    ) -> AsyncIterator[str]:
        async with self.http_client.stream("POST", self.llm_url, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                if line.endswith("[DONE]"):
                    break

                data = line.removeprefix("data:").strip()
                try:
                    chunk = json.loads(data)
                    delta = chunk["choices"][0]["delta"].get("content")
                    if delta:
                        yield delta
                except Exception:
                    continue

    async def _simple_response(
            self,
            payload: dict,
    ) -> str:
        response = await self.http_client.post(self.llm_url, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
```

Замініть першу версію `src/bot/llm.py` класом вище. Сервер надсилає фрагменти, іноді навіть частини слова. Якщо оновлювати чернетку після кожного фрагмента, можна перевищити ліміт Telegram. Між оновленнями продовжуйте накопичувати текст.

```python title="src/bot/text_utils.py"
def trim_text_smart(
        text: str,
        max_len: int = 4000,
        trim_marker: str = "…",
) -> str:
    if len(text) <= max_len:
        return text

    cut_len = max_len - len(trim_marker)
    candidate = text[:cut_len]

    newline_pos = candidate.rfind("\n")
    if newline_pos != -1:
        return candidate[:newline_pos] + trim_marker

    space_pos = candidate.rfind(" ")
    if space_pos != -1:
        return candidate[:space_pos] + trim_marker

    return candidate + trim_marker
```

Залиште місце для трьох крапок. За можливості обріжте текст на межі рядка або слова. У прикладі зупиняємося на 4 000 символах. У попередньому обробнику `/start` збережіть список `messages`, а код після нього замініть на `await stream_reply(message, llm_client, messages)`. Імпорти й функцію нижче додайте на рівні модуля.

```python title="src/bot/handlers/start.py"
import asyncio
from random import randint

from aiogram.exceptions import TelegramRetryAfter

from ..text_utils import trim_text_smart


async def stream_reply(message: Message, llm_client: LLMClient, messages: list[dict], temperature: float = 0.7):
    draft_id = randint(1, 100_000_000)
    loop = asyncio.get_running_loop()
    next_update = 0.0
    interval = 0.7
    text = ""
    stream = await llm_client.generate_response(messages=messages, stream=True, temperature=temperature)
    async for delta in stream:
        text += delta
        if len(text) > 4000:
            text = trim_text_smart(text)
            break
        if loop.time() < next_update or not text.strip():
            continue
        try:
            await message.bot.send_message_draft(
                chat_id=message.chat.id,
                message_thread_id=message.message_thread_id,
                draft_id=draft_id,
                text=text,
            )
        except TelegramRetryAfter as exc:
            interval += 0.1
            await asyncio.sleep(exc.retry_after)
        next_update = loop.time() + interval

    if text.strip():
        await message.answer(text)
        return text
    return None
```

![type:video](../images/project_threads_llm/streaming_demo.mp4)

## Історія повідомлень {: id="history" }

Уявіть, що в одній темі ви просите перекласти речення, а в іншій розв’язати задачу. Якщо зберігати історію лише за ідентифікатором користувача, модель отримає обидві розмови разом. Номер теми теж може повторюватися в різних приватних чатах. Тому ключ складається з обох ідентифікаторів.

Налаштування теми зберігатимемо в `LLMChatMeta`, а в `messages` лише запитання й відповіді. Системне повідомлення формуватимемо перед кожним запитом, щоб зміна ролі діяла одразу.

```python title="src/bot/storage.py"
from enum import StrEnum

from pydantic import Field, BaseModel


class Role(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    role: Role
    content: str

    def to_call_dict(self):
        return {
            "role": self.role.value,
            "content": self.content,
        }

    @classmethod
    def from_call_dict(
            cls,
            data: dict[str, str],
    ) -> "Message":
        return cls(
            role=Role(data["role"]),
            content=data["content"],
        )


class LLMChatMeta(BaseModel):
    user_id: int
    thread_id: int
    prompt_key: str = "default"
    temperature: float = 0.7


class LLMChat(BaseModel):
    meta: LLMChatMeta
    messages: list[Message] = Field(default_factory=list)

    @property
    def is_chat_start(self):
        return len(self.messages) <= 2


class InMemoryChatStorage:
    def __init__(self):
        self.__storage: dict[str, LLMChat] = dict()

    @staticmethod
    def _get_key(
            user_id: int,
            thread_id: int,
    ) -> str:
        return f"{user_id}_{thread_id}"

    async def create(
        self,
        user_id: int,
        thread_id: int,
    ) -> None:
        new_chat_key = self._get_key(user_id, thread_id)
        self.__storage[new_chat_key] = LLMChat(
            meta=LLMChatMeta(
                user_id=user_id,
                thread_id=thread_id,
            )
        )

    async def get(
            self,
            user_id: int,
            thread_id: int,
    ) -> LLMChat | None:
        return self.__storage.get(self._get_key(user_id, thread_id))

    async def update(
            self,
            user_id: int,
            thread_id: int,
            new_version: LLMChat,
    ):
        llm_chat_id = self._get_key(user_id, thread_id)
        self.__storage[llm_chat_id] = new_version


memory_chat_storage = InMemoryChatStorage()
```

Перевіримо ізоляцію розмов без моделі й Telegram. Додайте цей тест у кінець `storage.py` і виконайте `python src/bot/storage.py`. Відповідь має бути лише в темі 12 користувача 7. Якщо перевірки пройдуть, програма завершиться без повідомлень.

```python
async def check_history():
    store = InMemoryChatStorage()
    await store.create(7, 12)
    await store.create(7, 13)
    await store.create(8, 12)
    chat = await store.get(7, 12)
    chat.messages.append(Message(role=Role.USER, content="2 + 2?"))
    chat.messages.append(Message(role=Role.ASSISTANT, content="4"))
    await store.update(7, 12, chat)
    assert (await store.get(7, 12)).messages[-1].content == "4"
    assert (await store.get(7, 13)).messages == []
    assert (await store.get(8, 12)).messages == []


if __name__ == "__main__":
    import asyncio
    asyncio.run(check_history())
```

Залиште функцію `stream_reply` з попереднього розділу у файлі `start.py`. Після надсилання вона повертає остаточний текст. У `get_routers()` додайте цей роутер після `start.router`. У General поле `message_thread_id` порожнє. Щоб привітання потрапило до нової теми, передайте ідентифікатор, який повернув метод `create_forum_topic`.

```python title="src/bot/handlers/conversations.py"
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from ..llm import LLMClient
from ..storage import Message as Turn, Role, memory_chat_storage as store
from .start import stream_reply

router = Router()


@router.message(F.message_thread_id.is_(None), Command("new"))
async def new_chat(message: Message):
    topic = await message.bot.create_forum_topic(
        chat_id=message.chat.id, name="Новий чат"
    )
    thread = topic.message_thread_id
    await store.create(message.from_user.id, thread)
    await message.bot.send_message(
        chat_id=message.chat.id, message_thread_id=thread, text="Напишіть тут перше запитання."
    )


@router.message(F.text, F.message_thread_id.is_(None))
async def in_general(message: Message):
    await message.answer("Перейдіть до General і надішліть /new.")


@router.message(F.text, F.message_thread_id)
async def in_topic(message: Message, llm_client: LLMClient):
    user, thread = message.from_user.id, message.message_thread_id
    chat = await store.get(user, thread)
    if chat is None:
        await message.answer("Перейдіть до General і надішліть /new.")
        return
    question = Turn(role=Role.USER, content=message.text)
    prompt = {"role": "system", "content": "Допомагай користувачеві з його запитаннями."}
    history = [m.to_call_dict() for m in chat.messages]
    reply = await stream_reply(message, llm_client, [prompt, *history, question.to_call_dict()])
    if reply:
        chat.messages.extend([question, Turn(role=Role.ASSISTANT, content=reply)])
        await store.update(user, thread, chat)
```

Двічі надішліть `/new`. В одній темі назвіть своє ім’я, а в іншій запитайте, як вас звати. Перевірте історію, яку бот надсилає моделі. Після кожної успішної відповіді в ній з’являються рівно два повідомлення. Чернетки туди не потрапляють. Після перезапуску сховище порожнє, тому в старій темі бот пропонує повернутися до General. Для тривалого зберігання перенесіть операції сховища в базу даних.

У [готовому проєкті](https://github.com/VAIPROG/aiogram-3-guide/tree/master/code/project_threads_llm/final_version/src/bot/handlers) цей роутер розділено між файлами. Зібрати їх за наведеною нижче схемою можна, коли всі модулі вже створено. Загальний обробник для General реєструйте останнім у своїй групі. У темах спершу обробляйте вибір ролі й команди, а потім звичайний текст.

```python
from aiogram import Router, F

from . import (
    chat_in_general_topic,
    chat_in_topic,
    commands_in_topic,
    in_topic_persona_choose,
    new_chat_creation,
    start,
)

general_topic_router = Router()
general_topic_router.message.filter(F.message_thread_id.is_(None))
general_topic_router.include_routers(
    start.router,
    new_chat_creation.router,
    chat_in_general_topic.router,
)

in_topic_router = Router()
in_topic_router.include_routers(
    in_topic_persona_choose.router,
    commands_in_topic.router,
    chat_in_topic.router,
)


def get_routers() -> list[Router]:
    return [
        general_topic_router,
        in_topic_router,
    ]
```

![Історія повідомлень](../images/project_threads_llm/off_thread_message_problem.png)

![Історія повідомлень](../images/project_threads_llm/topic_history_preserved.png)

## Ролі співрозмовника {: id="personas" }

Запитайте, чому трава зелена. Помічник пояснить роль хлорофілу, а оповідач може розповісти, як гноми вночі фарбують кожну травинку. Вибір зберігаємо окремо для кожної теми. Другий персонаж навмисно вигадує відповіді.

![Виберіть стиль розмови.](../images/uk/project_threads_llm/persona_dark.png#only-dark)
![Виберіть стиль розмови.](../images/uk/project_threads_llm/persona_light.png#only-light)

У `__main__.py` імпортуйте `FSMStrategy` з `aiogram.fsm.strategy` і передайте диспетчеру `fsm_strategy=FSMStrategy.USER_IN_TOPIC`. Стан, який отримує обробник `/new`, належить General. Для створеної теми потрібен окремий контекст із її ідентифікатором. Тоді вибір в одній темі не змінюватиме іншу. Замініть попередній обробник `new_chat` цим кодом перед обробниками тексту.

```python title="src/bot/handlers/conversations.py"
from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.base import StorageKey
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder


class NewChatFlow(StatesGroup):
    choosing_persona = State()


class ChoosePromptFactory(CallbackData, prefix="prompt_style"):
    style: str


prompts = {
    "default": {"name": "Помічник", "temperature": 0.1,
                "prompt": "Відповідай точно й стисло. Якщо не знаєш відповіді, скажи про це."},
    "liar": {"name": "Оповідач", "temperature": 1.4,
             "prompt": "Вигадай кумедне пояснення за законами уявного світу."},
}


def make_prompt_keyboard():
    builder = InlineKeyboardBuilder()
    for key, preset in prompts.items():
        builder.button(text=preset["name"], callback_data=ChoosePromptFactory(style=key))
    return builder.adjust(1).as_markup()


@router.message(F.message_thread_id.is_(None), Command("new"))
async def new_chat(message: Message, state: FSMContext):
    bot = message.bot
    user = message.from_user.id
    topic = await bot.create_forum_topic(chat_id=message.chat.id, name="Нова розмова")
    thread = topic.message_thread_id
    await store.create(user, thread)
    key = StorageKey(bot_id=bot.id, chat_id=message.chat.id, user_id=user, thread_id=thread)
    topic_state = FSMContext(storage=state.storage, key=key)
    await topic_state.set_state(NewChatFlow.choosing_persona)
    await bot.send_message(
        chat_id=message.chat.id, message_thread_id=thread,
        text="Виберіть стиль розмови.", reply_markup=make_prompt_keyboard(),
    )


@router.callback_query(NewChatFlow.choosing_persona, ChoosePromptFactory.filter())
async def select_style(callback: CallbackQuery, callback_data: ChoosePromptFactory,
                       state: FSMContext):
    user = callback.from_user.id
    thread = callback.message.message_thread_id
    chat = await store.get(user, thread)
    preset = prompts.get(callback_data.style)
    if chat is None or preset is None:
        await callback.answer("Створіть нову тему за допомогою /new.", show_alert=True)
        return
    chat.meta.prompt_key = callback_data.style
    chat.meta.temperature = preset["temperature"]
    await store.update(user, thread, chat)
    await state.clear()
    await callback.answer()
    await callback.message.edit_text(f"Стиль розмови. {preset['name']}")


@router.message(NewChatFlow.choosing_persona, F.text)
async def wait_for_style(message: Message):
    await message.answer("Виберіть стиль розмови.")
```

У функції `in_topic` замініть рядки від `prompt` до виклику `stream_reply` включно. Кнопка передає короткий ключ. За ним бот знаходить інструкцію й температуру, а після вибору прибирає клавіатуру. Залиште код збереження відповіді.

```python
prompt = {"role": "system", "content": prompts[chat.meta.prompt_key]["prompt"]}
history = [m.to_call_dict() for m in chat.messages]
reply = await stream_reply(
    message, llm_client, [prompt, *history, question.to_call_dict()],
    temperature=chat.meta.temperature,
)
```

![type:video](../images/project_threads_llm/personas_demo.mp4)

## Назва розмови {: id="title" }

Коли всі теми називаються «Нова розмова», знайти потрібну важко. Після першої відповіді попросимо модель дібрати назву за початковим запитанням. Окремий запит не потрапить до історії. Якщо він не вдасться, залишиться початкова назва.

```python title="src/bot/handlers/conversations.py"
import asyncio
import logging

from aiogram.exceptions import TelegramAPIError

title_tasks = set()


async def update_topic_title(message: Message, llm_client: LLMClient):
    try:
        result = await llm_client.generate_response(
            model="local", stream=False, temperature=0.2,
            messages=[
                {"role": "system", "content": "Добери стислу українську назву за запитом користувача. Поверни один рядок до 128 символів без лапок і форматування."},
                {"role": "user", "content": message.text},
            ],
        )
        title = " ".join(result.split())[:128].strip()
        if title:
            await message.bot.edit_forum_topic(
                chat_id=message.chat.id,
                message_thread_id=message.message_thread_id,
                name=title,
            )
    except Exception:
        logging.exception("Could not generate topic title")
```

Вставте цей код у блок `if reply:` одразу після `await store.update(...)` у функції `in_topic`. Після першого обміну в історії два повідомлення. Зберігайте посилання на фонове завдання до його завершення.

```python
if chat.is_chat_start:
    task = asyncio.create_task(update_topic_title(message, llm_client))
    title_tasks.add(task)
    task.add_done_callback(title_tasks.discard)
```

![Назва розмови](../images/project_threads_llm/topic_auto_rename.png)

## Перейменування й обране {: id="favorite" }

Зареєструйте обробники перед `in_topic`, щоб команди не потрапили до моделі як запитання. Перш ніж надсилати `/rename_topic`, дочекайтеся завершення автоматичного перейменування, інакше фонове завдання може перезаписати вашу назву.

```python title="src/bot/handlers/conversations.py"
from aiogram.filters import CommandObject


@router.message(F.message_thread_id, Command("rename_topic"))
async def rename_topic(message: Message, command: CommandObject):
    name = (command.args or "").strip()
    if not 1 <= len(name) <= 128:
        await message.answer("/rename_topic Подорож до Кіото")
        return
    try:
        await message.bot.edit_forum_topic(
            chat_id=message.chat.id, message_thread_id=message.message_thread_id,
            name=name,
        )
    except TelegramAPIError:
        await message.answer("Не вдалося оновити тему.")


@router.message(F.message_thread_id, Command("favorite"))
async def favorite(message: Message):
    try:
        await message.bot.edit_forum_topic(
            chat_id=message.chat.id, message_thread_id=message.message_thread_id,
            icon_custom_emoji_id="5235579393115438657",
        )
    except TelegramAPIError:
        await message.answer("Не вдалося оновити тему.")
```

Команда `/favorite` змінює піктограму теми. Історія зберігається, а чат залишається на своєму місці. Щоб вибрати іншу піктограму, викличте `await bot.get_forum_topic_icon_stickers()` і візьміть `custom_emoji_id` потрібного стікера.

![Перейменування й обране](../images/project_threads_llm/rename_and_favorite.png)
