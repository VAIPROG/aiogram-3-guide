---
title: "用话题管理对话的 AI 机器人"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

[Bot API 9.3](https://core.telegram.org/bots/api-changelog#december-31-2025) 和 [9.4](https://core.telegram.org/bots/api-changelog#february-9-2026) 为机器人私聊引入了话题。本项目用 aiogram 3.25.0 为每个话题维护独立的本地语言模型对话，并在 Telegram 中逐步显示回答。

<!-- more -->

本文是精简版教程。各文件的中间版本见[俄文原文](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/)。[项目目录](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm)中有初始版和完整版机器人。

## 功能与限制 {: id="limits" }

我们在本地运行 [Qwen2.5-7B-Instruct](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF)。模型约占 7–8 GB 内存，家用电脑或价格较低的 VPS 就能用于这次实验。作者使用的服务器配置如下。

```plain
OS: Debian GNU/Linux 12 (bookworm) x86_64
Kernel: 6.1.0-17-amd64
CPU: Intel Xeon E3-1231 v3 (8) @ 3.800GHz
GPU: 02:00.0 Matrox Electronics Systems Ltd. MGA G200e [Pilot] ServerEngines
Memory: 9976MiB / 31825MiB
```

为了集中精力处理 Telegram 消息，我们把聊天记录保存在内存中。机器人重启后，记录就会消失。如果希望重启后还能继续之前的对话，可以改用 PostgreSQL 或 Redis。

从 Bot API 9.4 起，机器人私聊支持两种话题管理方式。

1. 用户在话题之外发送消息时，Telegram 会自动新建话题并把消息移进去。
2. 由机器人管理话题。用户无法自行创建或删除话题。

![功能与限制](../images/project_threads_llm/schema1.png)

第一种方式类似 ChatGPT，每段对话都有自己的话题。但修改设置的命令也会落在某个话题里。可以考虑把设置移到网页应用中。

这里采用第二种方式。机器人收到命令后创建一个与模型聊天的话题，General（ID 为 `0`）则留给设置和系统通知。这样做会多一步操作。机器人建好话题后，用户还得点一下才能进入。

从 `initial_version` 目录开始。里面已经配置好了路由、设置和日志。将 `settings.example.toml` 复制为 `settings.toml`，填入机器人的令牌。请勿公开这个文件。

## 启用话题 {: id="enable" }

打开 **@BotFather 小程序**，选中机器人，进入 **Bot Settings → Threads Settings**。第一个开关用于启用话题。第二个开关关闭时，Telegram 自动创建话题，打开时则由机器人管理。本例需要打开两个开关。

![启用话题](../images/project_threads_llm/botfather_enable_threads.png)

!!! warning "Threaded Mode 下的购买手续费"
    本文写作时，BotFather 提示在该模式下购买商品需额外支付 15% 的手续费。如果机器人没有涉及 Telegram Stars 的购买交易，就不会产生这笔费用。接入支付前，请通过开关下方的链接核对最新条款。

## 调用模型 {: id="llm" }

从 [Hugging Face](https://huggingface.co/lmstudio-community/Qwen2.5-7B-Instruct-GGUF/tree/main) 下载 Q4_K_M 版本的 GGUF 文件，保存为 `models/qwen2.5-7b-instruct-q4_k_m.gguf`。添加 llama.cpp 服务，并将它设为 `bot` 的依赖项。本例关闭了自动重启。若需长期运行，可考虑使用 `unless-stopped`。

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

创建访问模型的客户端。第一次请求先等完整回答返回，再读取第一个候选答案的文本。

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

在配置文件中添加 `LLMConfig` 类和 `llm` 字段。保留 `Settings` 类的其余部分，包括读取 TOML 文件的代码。

```python title="src/bot/config_reader.py"

class LLMConfig(BaseModel):
    url: str

class Settings(BaseSettings):
    bot: BotConfig
    logs: LogConfig
    llm: LLMConfig
```

机器人运行期间共用一个 HTTP 客户端。调度器会根据参数名将两个客户端传给处理器，并在机器人退出时关闭 HTTP 客户端。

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

将以下配置追加到 `settings.toml`。在 Compose 网络中，可以通过服务名 `llm` 访问模型服务。

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

用下面的代码替换原来的 `/start` 处理器。先问一个固定的问题，就能在添加聊天记录之前验证从接收命令到发回答案的整个过程。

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
            "content": "你是一名助手，帮助用户完成各种任务。"
        },
        {
            "role": "user",
            "content": "你是谁？"
        }
    ]
    response_text: str = await llm_client.generate_response(
        model="local",
        messages=messages,
        temperature=0.7,
    )
    await message.answer(response_text)
```

下一轮对话需要发送哪些内容？

* **聊天记录。** 这个接口不保存对话状态。我们发送了两条消息，模型返回了第三条。要继续提问，就把这三条消息和新问题一起发过去。每次请求前都可以编辑历史消息。
* **角色。** `user` 代表提问的用户，`assistant` 代表回答的模型，`system` 用于说明任务和背景。例如，在系统提示词中放入 `{{%DATE%}}`，每次请求前都将它替换成当天的日期。
* **温度。** 较低的温度能让回答更可预测。规则严格的任务适合较低的温度，角色扮演则可以调高。设为零可以减少变化，但不能保证在所有系统上都得到完全相同的结果。这里先用 `0.7`，再根据模型开发者的建议调整。

想了解语言模型的工作原理，可以观看[这段入门视频](https://youtu.be/LPZh9BOjkQs)。

运行 `docker compose up --build`。等机器人开始轮询、llama.cpp 加载完模型后，发送 `/start`。实际收到的回答可能与截图不同。

![模型回复 /start](../images/project_threads_llm/llm_response_simple.png)

## 流式输出文本 {: id="streaming" }

逐行读取 `data:`，直到收到 `[DONE]`。把 `choices[0].delta.content` 中的新文本追加到缓冲区。每隔 0.7 秒用相同的 `draft_id` 和 `message_thread_id` 发送整个缓冲区。遇到 `TelegramRetryAfter` 时等待 `retry_after` 秒。文本不能超过 4096 个字符。草稿会自动消失，所以流结束后还要发送正式回复。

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

用上面的类替换第一版 `src/bot/llm.py`。服务器分段返回文本，有时一段只有一个词的一部分。每收到一段就更新草稿很容易触发 Telegram 的频率限制。在两次更新之间继续累积文本即可。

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

为省略号留出空间，尽量在换行符或空格处截断。如果找不到分隔符，就按字符数截断。本例将上限设为 4,000 个字符。在之前的 `/start` 处理器中保留 `messages` 列表，将后面的代码替换为 `await stream_reply(message, llm_client, messages)`。以下导入和函数放在模块顶层。

```python title="src/bot/handlers/start.py"
import asyncio
from random import randint

from aiogram.exceptions import TelegramRetryAfter

from ..text_utils import trim_text_smart


async def stream_reply(message: Message, llm_client: LLMClient, messages: list[dict]):
    draft_id = randint(1, 100_000_000)
    loop = asyncio.get_running_loop()
    next_update = 0.0
    interval = 0.7
    text = ""
    stream = await llm_client.generate_response(messages=messages, stream=True)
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

## 对话历史 {: id="history" }

假设你在一个话题中请机器人翻译句子，在另一个话题中请它解题。如果只按用户 ID 保存记录，模型在解题时也会看到翻译请求。不同私聊中的话题 ID 也可能相同，因此需要把用户 ID 和话题 ID 组合起来作为键。

用 `LLMChatMeta` 保存话题设置，`messages` 只保存用户的问题和助手的回答。每次请求时重新生成系统消息，这样切换角色后就能立即生效。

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

不用启动模型或连接 Telegram 就能验证对话是否隔离。把下面的测试追加到 `storage.py` 末尾，运行 `python src/bot/storage.py`。只有用户 7 的话题 12 中应该有答案。测试通过时程序会直接退出，没有输出。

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

把上一节的 `stream_reply` 保留在 `start.py` 中。它发送最终消息后会返回文本。在 `get_routers()` 中把以下路由放到 `start.router` 之后。在 General 中，`message_thread_id` 为空。发送欢迎消息时必须指定 `create_forum_topic` 返回的话题 ID，否则消息会出现在 General 中。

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
        chat_id=message.chat.id, name="新对话"
    )
    thread = topic.message_thread_id
    await store.create(message.from_user.id, thread)
    await message.bot.send_message(
        chat_id=message.chat.id, message_thread_id=thread, text="请在这里发送第一个问题。"
    )


@router.message(F.text, F.message_thread_id.is_(None))
async def in_general(message: Message):
    await message.answer("请回到 General 发送 /new。")


@router.message(F.text, F.message_thread_id)
async def in_topic(message: Message, llm_client: LLMClient):
    user, thread = message.from_user.id, message.message_thread_id
    chat = await store.get(user, thread)
    if chat is None:
        await message.answer("请回到 General 发送 /new。")
        return
    question = Turn(role=Role.USER, content=message.text)
    prompt = {"role": "system", "content": "请帮助用户解答问题。"}
    history = [m.to_call_dict() for m in chat.messages]
    reply = await stream_reply(message, llm_client, [prompt, *history, question.to_call_dict()])
    if reply:
        chat.messages.extend([question, Turn(role=Role.ASSISTANT, content=reply)])
        await store.update(user, thread, chat)
```

发送两次 `/new`。在一个话题里告诉机器人你的名字，在另一个话题里问它你叫什么。检查发给模型的消息列表，确认两个话题各自独立。每次成功问答只会增加两条记录，草稿更新不会写入历史。重启后内存中的记录会消失，因此机器人会提示旧话题里的用户回到 General。需要长期保存时，可以让存储类的方法读写数据库。

[完整项目](https://github.com/VAIPROG/aiogram-3-guide/tree/master/code/project_threads_llm/final_version/src/bot/handlers)将上述路由拆分到了多个文件。等这些模块都创建好后，再按下面的顺序注册。General 的兜底处理器放在该组最后。在话题内，先处理角色选择和命令，再处理普通文本。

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

![对话历史](../images/project_threads_llm/off_thread_message_problem.png)

![对话历史](../images/project_threads_llm/topic_history_preserved.png)

## 角色选择 {: id="personas" }

为每个角色准备一条系统提示。用内联按钮展示选项，通过 `ChoosePromptFactory` 编码用户选择，并保存到该话题的状态中。先处理回调，再处理普通文本。发送请求时，把选中的系统消息放在历史记录之前。

![type:video](../images/project_threads_llm/personas_demo.mp4)

## 生成话题标题 {: id="title" }

收到第一条消息时，在后台启动 `update_topic_title`。要求模型生成不带格式且最多 128 个字符的标题。去掉首尾空白，确认结果非空，再用同一聊天和话题的 ID 调用 `edit_forum_topic`。

![生成话题标题](../images/project_threads_llm/topic_auto_rename.png)

## 重命名和收藏 {: id="favorite" }

用 `/rename_topic 新标题` 替换自动生成的名称。修改前检查 `command.args`。`/favorite` 通过 `icon_custom_emoji_id` 更改图标。这两个命令都应在向模型转发文本的处理函数之前注册。

![重命名和收藏](../images/project_threads_llm/rename_and_favorite.png)
