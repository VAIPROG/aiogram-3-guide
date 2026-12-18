---
title: "An AI bot with conversation topics"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

[Bot API 9.3](https://core.telegram.org/bots/api-changelog#december-31-2025) and [9.4](https://core.telegram.org/bots/api-changelog#february-9-2026) brought topics to private bot chats. We’ll use aiogram 3.25.0 to keep a separate conversation with a local language model in each topic, then stream its answer into Telegram.

<!-- more -->

This is a condensed walkthrough. Follow the [Russian article](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/) for intermediate versions of each file. The [project directory](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm) contains the starter and finished bots.

## Capabilities and limits {: id="limits" }

We’ll run [Qwen2.5-7B-Instruct](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF) locally. The model takes about 7–8 GB of RAM. A home computer or a modest VPS will do. Here’s the machine the author used.

```plain
OS: Debian GNU/Linux 12 (bookworm) x86_64
Kernel: 6.1.0-17-amd64
CPU: Intel Xeon E3-1231 v3 (8) @ 3.800GHz
GPU: 02:00.0 Matrox Electronics Systems Ltd. MGA G200e [Pilot] ServerEngines
Memory: 9976MiB / 31825MiB
```

We’ll keep messages in memory so we can focus on Telegram. Restarting the bot clears the history. If conversations need to survive restarts, store them in PostgreSQL or Redis.

Bot API 9.4 offers two ways to manage topics in a private chat.

1. Telegram creates a topic for each message sent outside a topic and moves the message there.
2. The bot manages topics. Users can’t create or delete them themselves.

![Capabilities and limits](../images/project_threads_llm/schema1.png)

The first option feels like ChatGPT. Each conversation has a home, but commands for changing settings also end up in a topic. You could move settings into a web app.

We’ll take the second approach. A command creates a topic for talking to the model. General (ID `0`) stays available for settings and notices. The trade-off is an extra tap. Creating a topic doesn’t take the user into it.

Start in `initial_version`, which already has a router, configuration and logging. Copy `settings.example.toml` to `settings.toml` and set the bot token there. Keep that file private.

## Enabling topics {: id="enable" }

Open the **@BotFather Mini App**, select the bot and go to **Bot Settings → Threads Settings**. Enable **Threaded Mode**. Turn on **Disallow users to create new threads** to let the bot manage topics. Leave **Sidebar Mode** off to match the screenshots.

![BotFather · Threads Settings](../images/project_threads_llm/threads_settings.png)

!!! warning "Purchases in Threaded Mode"
    When the article was written, BotFather listed an additional 15% fee on purchases in Threaded Mode. A bot without Telegram Stars purchases incurred no extra charge. Check the terms linked below the switches before enabling payments.

## Calling the model {: id="llm" }

Download the Q4_K_M GGUF file from [Hugging Face](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF/tree/main). Save it as `models/qwen2.5-7b-instruct-q4_k_m.gguf`. Add the llama.cpp service and make `bot` depend on it. This example disables automatic restarts. For a long-running service you might prefer `unless-stopped`.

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

Create the client below. For our first request, wait for the complete answer and read the first choice.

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

Add `LLMConfig` and the `llm` field to the existing settings. Keep the rest of the `Settings` class, including the TOML loader.

```python title="src/bot/config_reader.py"

class LLMConfig(BaseModel):
    url: str

class Settings(BaseSettings):
    bot: BotConfig
    logs: LogConfig
    llm: LLMConfig
```

Create a single HTTP client for the lifetime of the bot. The dispatcher passes both clients to handlers by name and closes the HTTP client on shutdown.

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

Append this section to `settings.toml`. Inside Compose, the hostname `llm` resolves to the model service.

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

Replace the placeholder for `/start` with a fixed question. That way we can test the entire path before adding conversation history.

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
            "content": "You are a helpful assistant. Help users with a variety of tasks."
        },
        {
            "role": "user",
            "content": "Who are you?"
        }
    ]
    response_text: str = await llm_client.generate_response(
        model="local",
        messages=messages,
        temperature=0.7,
    )
    await message.answer(response_text)
```

What happens on the next turn?

* **History.** This endpoint keeps no conversation state. We sent two messages and received a third. To ask a follow-up, send those three messages plus the new question. You control which messages go into each request.
* **Roles.** `user` asks and `assistant` answers. The `system` message describes the task and context. For example, put `{{%DATE%}}` in a prompt and replace it with today’s date before every request.
* **Temperature.** Lower values make the output more predictable. Try a low value for strict rules and a higher one for role-play. Zero reduces variation but doesn’t guarantee identical results on every system. We start at `0.7`. Check the model’s recommendations.

For more background, watch [this introduction to language models](https://youtu.be/LPZh9BOjkQs).

Run `docker compose up --build`. Wait for polling to start and for llama.cpp to finish loading the model. Send `/start`. The wording may differ from the screenshot.

![The model replies to /start](../images/project_threads_llm/llm_response_simple.png)

## Streaming text {: id="streaming" }

Read each `data:` line until `[DONE]`. Append the new text from `choices[0].delta.content` to a buffer. Send the entire buffer with the same `draft_id` and `message_thread_id` every 0.7 seconds. If Telegram returns `TelegramRetryAfter`, wait for `retry_after`. Keep the text within 4096 characters and send a permanent reply after the stream ends. A draft disappears on its own.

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

Replace the first version of `src/bot/llm.py` with the class above. The server sends fragments, sometimes just part of a word. Updating Telegram for every fragment can trigger a rate limit. Keep collecting text between updates.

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

Reserve room for the ellipsis and cut at a newline or space when possible. The example stops at 4,000 characters. In the previous `/start` handler keep the `messages` list and replace everything after it with `await stream_reply(message, llm_client, messages)`. Add these imports and the helper at module level.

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

## Conversation history {: id="history" }

Imagine asking the bot to translate a sentence in one topic and solve a problem in another. If you index history by user alone, the second request includes the first conversation. A thread ID alone can also repeat across private chats. Use both IDs as the key.

Keep the topic settings in `LLMChatMeta`. Store only user questions and assistant replies in `messages`. Build the system message for each request so that a change of persona takes effect immediately.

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

To test isolation without a model or Telegram, append this check to `storage.py` and run `python src/bot/storage.py`. Only user 7 in topic 12 should see the answer. A successful run finishes silently.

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

Keep `stream_reply` from the previous section in `start.py`. It returns the final text after sending it. Add the following router after `start.router` in `get_routers()`. In General, `message_thread_id` is absent. Send the welcome message explicitly to the ID returned by `create_forum_topic`, or it will appear in General.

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
        chat_id=message.chat.id, name="New chat"
    )
    thread = topic.message_thread_id
    await store.create(message.from_user.id, thread)
    await message.bot.send_message(
        chat_id=message.chat.id, message_thread_id=thread, text="Send your first question here."
    )


@router.message(F.text, F.message_thread_id.is_(None))
async def in_general(message: Message):
    await message.answer("Open General and send /new.")


@router.message(F.text, F.message_thread_id)
async def in_topic(message: Message, llm_client: LLMClient):
    user, thread = message.from_user.id, message.message_thread_id
    chat = await store.get(user, thread)
    if chat is None:
        await message.answer("Open General and send /new.")
        return
    question = Turn(role=Role.USER, content=message.text)
    prompt = {"role": "system", "content": "Help the user with their questions."}
    history = [m.to_call_dict() for m in chat.messages]
    reply = await stream_reply(message, llm_client, [prompt, *history, question.to_call_dict()])
    if reply:
        chat.messages.extend([question, Turn(role=Role.ASSISTANT, content=reply)])
        await store.update(user, thread, chat)
```

Try `/new` twice. Tell the bot your name in one topic and ask for it in the other. Check the outgoing history to verify isolation. Each successful turn adds exactly two messages. Draft updates never enter the history. A restart empties the store, so the handler directs users of old topics back to General. For persistent conversations, replace the storage methods with database operations.

The [finished project](https://github.com/VAIPROG/aiogram-3-guide/tree/master/code/project_threads_llm/final_version/src/bot/handlers) splits this router across files. Use the following layout once those modules exist. Register the General fallback last in its group and persona and command handlers before ordinary topic text.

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

![Conversation history](../images/project_threads_llm/off_thread_message_problem.png)

![Conversation history](../images/project_threads_llm/topic_history_preserved.png)

## Personas {: id="personas" }

Try asking why grass is green. The assistant should explain the role of chlorophyll. The storyteller might tell you that gnomes paint each blade at night. Store the choice separately for each topic. The second preset deliberately invents answers.

![Choose a style for this conversation.](../images/en/project_threads_llm/persona_dark.png#only-dark)
![Choose a style for this conversation.](../images/en/project_threads_llm/persona_light.png#only-light)

Set `fsm_strategy=FSMStrategy.USER_IN_TOPIC` on the dispatcher in `__main__.py`. Import `FSMStrategy` from `aiogram.fsm.strategy`. The state passed to `/new` belongs to General. Build a separate context using the new thread ID so a choice in one topic cannot change another. Replace the previous `new_chat` handler with this code, placing it before the text handlers.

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
    "default": {"name": "Assistant", "temperature": 0.1,
                "prompt": "Answer accurately and briefly. Admit uncertainty."},
    "liar": {"name": "Storyteller", "temperature": 1.4,
             "prompt": "Make up a playful explanation set in an imaginary world."},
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
    topic = await bot.create_forum_topic(chat_id=message.chat.id, name="New chat")
    thread = topic.message_thread_id
    await store.create(user, thread)
    key = StorageKey(bot_id=bot.id, chat_id=message.chat.id, user_id=user, thread_id=thread)
    topic_state = FSMContext(storage=state.storage, key=key)
    await topic_state.set_state(NewChatFlow.choosing_persona)
    await bot.send_message(
        chat_id=message.chat.id, message_thread_id=thread,
        text="Choose a style for this conversation.", reply_markup=make_prompt_keyboard(),
    )


@router.callback_query(NewChatFlow.choosing_persona, ChoosePromptFactory.filter())
async def select_style(callback: CallbackQuery, callback_data: ChoosePromptFactory,
                       state: FSMContext):
    user = callback.from_user.id
    thread = callback.message.message_thread_id
    chat = await store.get(user, thread)
    preset = prompts.get(callback_data.style)
    if chat is None or preset is None:
        await callback.answer("Please create a new topic with /new.", show_alert=True)
        return
    chat.meta.prompt_key = callback_data.style
    chat.meta.temperature = preset["temperature"]
    await store.update(user, thread, chat)
    await state.clear()
    await callback.answer()
    await callback.message.edit_text(f"Selected style. {preset['name']}")


@router.message(NewChatFlow.choosing_persona, F.text)
async def wait_for_style(message: Message):
    await message.answer("Choose a style for this conversation.")
```

In `in_topic`, replace the lines from `prompt` through the call to `stream_reply`. The button carries a short key. The server looks up the prompt and temperature, then removes the keyboard after selection. Keep the existing code that stores the reply.

```python
prompt = {"role": "system", "content": prompts[chat.meta.prompt_key]["prompt"]}
history = [m.to_call_dict() for m in chat.messages]
reply = await stream_reply(
    message, llm_client, [prompt, *history, question.to_call_dict()],
    temperature=chat.meta.temperature,
)
```

![type:video](../images/project_threads_llm/personas_demo.mp4)

## Naming a conversation {: id="title" }

A row of topics all called “New chat” is hard to navigate. After the first reply, use the initial question to generate a title. A separate request keeps the title out of the conversation. If it fails, the original name stays in place.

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
                {"role": "system", "content": "Write a short English title for the request. Return only one line of plain text without quotes, at most 128 characters."},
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

Put this inside `if reply:` immediately after `await store.update(...)` in `in_topic`. The first exchange has two messages. Keep a reference to each background task until it finishes.

```python
if chat.is_chat_start:
    task = asyncio.create_task(update_topic_title(message, llm_client))
    title_tasks.add(task)
    task.add_done_callback(title_tasks.discard)
```

![Naming a conversation](../images/project_threads_llm/topic_auto_rename.png)

## Renaming and favorites {: id="favorite" }

Register these handlers before `in_topic` so the model never receives the commands as questions. Wait for automatic naming to finish before using `/rename_topic`, or the background task could overwrite your edit.

```python title="src/bot/handlers/conversations.py"
from aiogram.filters import CommandObject


@router.message(F.message_thread_id, Command("rename_topic"))
async def rename_topic(message: Message, command: CommandObject):
    name = (command.args or "").strip()
    if not 1 <= len(name) <= 128:
        await message.answer("/rename_topic Trip to Kyoto")
        return
    try:
        await message.bot.edit_forum_topic(
            chat_id=message.chat.id, message_thread_id=message.message_thread_id,
            name=name,
        )
    except TelegramAPIError:
        await message.answer("Could not update the topic.")


@router.message(F.message_thread_id, Command("favorite"))
async def favorite(message: Message):
    try:
        await message.bot.edit_forum_topic(
            chat_id=message.chat.id, message_thread_id=message.message_thread_id,
            icon_custom_emoji_id="5235579393115438657",
        )
    except TelegramAPIError:
        await message.answer("Could not update the topic.")
```

Try `/favorite` in a topic. It replaces the icon without pinning the chat or changing the stored history. To pick another icon, inspect the stickers returned by `await bot.get_forum_topic_icon_stickers()` and use a sticker’s `custom_emoji_id`.

![Renaming and favorites](../images/project_threads_llm/rename_and_favorite.png)
