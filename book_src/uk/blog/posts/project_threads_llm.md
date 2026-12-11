---
title: "ШІ-бот з окремими темами для розмов"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

З Bot API 9.3 і 9.4 у приватних чатах із ботами з’явилися теми. За допомогою aiogram 3.25.0 збережемо в кожній темі окрему розмову з локальною мовною моделлю й виводитимемо відповідь поступово.

<!-- more -->

Це скорочений опис проєкту. Проміжні версії файлів є в [російському оригіналі](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/). У [каталозі проєкту](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm) знайдете початкову й готову версії бота.

## Можливості й обмеження {: id="limits" }

Для локального запуску Qwen2.5-7B-Instruct у прикладі знадобилося 7–8 ГБ оперативної пам’яті. Історія зникає після перезапуску. Її можна перенести в Redis чи PostgreSQL. Telegram може сам створювати теми для нових розмов. У нас теми створює бот за командою, тож загальна тема залишається для налаштувань і команд. Нову тему треба відкрити вручну.

![Можливості й обмеження](../images/project_threads_llm/schema1.png)

## Як увімкнути теми {: id="enable" }

У мінізастосунку @BotFather виберіть бота й відкрийте **Bot Settings → Threads Settings**. Увімкніть обидва перемикачі. Перший вмикає теми, другий передає керування ними боту.

![Як увімкнути теми](../images/project_threads_llm/botfather_enable_threads.png)

## Запит до моделі {: id="llm" }

Почніть з `initial_version`. Підключіть файл GGUF до сервісу llama.cpp і вкажіть адресу в `settings.toml`. У Compose назва сервісу — `llm`. Передайте через диспетчер один `httpx.AsyncClient` і закрийте його під час зупинки. Перш ніж вмикати потік, перевірте один запит через `/start`.

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

![Запит до моделі](../images/project_threads_llm/llm_response_simple.png)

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
            async for line in response.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                if line.endswith("[DONE]"):
                    break

                data = line.removeprefix("data: ").strip()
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

![type:video](../images/project_threads_llm/streaming_demo.mp4)

## Історія повідомлень {: id="history" }

Використайте пару `(user_id, message_thread_id)` як ключ. У загальній темі обробіть `/new`, викличте `create_forum_topic` й надішліть привітання в нову тему. Зберігайте запит і кінцеву відповідь по одному разу. Спершу зареєструйте роутер загальної теми, щоб сторонні повідомлення не потрапили в контекст моделі.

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

Задайте кожній ролі системну інструкцію. Покажіть варіанти на інлайн-кнопках і закодуйте вибір через `ChoosePromptFactory`. Збережіть його у стані теми. Обробіть callback перед загальним обробником тексту й поставте системну інструкцію перед історією в запиті до моделі.

![type:video](../images/project_threads_llm/personas_demo.mp4)

## Назва розмови {: id="title" }

Після першого повідомлення запустіть `update_topic_title` у фоновому режимі. Попросіть назву без форматування до 128 символів. Приберіть зайві пробіли, перевірте, чи результат непорожній, і викличте `edit_forum_topic` з тими самими ідентифікаторами чату й теми.

![Назва розмови](../images/project_threads_llm/topic_auto_rename.png)

## Перейменування й обране {: id="favorite" }

Команда `/rename_topic Нова назва` замінює згенеровану назву. Перед зміною перевірте `command.args`. Команда `/favorite` змінює піктограму через `icon_custom_emoji_id`. Зареєструйте обидві команди перед обробником запитів до моделі.

![Перейменування й обране](../images/project_threads_llm/rename_and_favorite.png)
