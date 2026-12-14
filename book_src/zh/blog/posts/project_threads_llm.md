---
title: "用话题管理对话的 AI 机器人"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

Bot API 9.3 和 9.4 为机器人私聊引入了话题。本项目用 aiogram 3.25.0 为每个话题维护独立的本地语言模型对话，并在 Telegram 中逐步显示回答。

<!-- more -->

本文是精简版教程。各文件的中间版本见[俄文原文](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/)。[项目目录](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm)中有初始版和完整版机器人。

## 功能与限制 {: id="limits" }

示例在本地运行 Qwen2.5-7B-Instruct，约占 7–8 GB 内存。历史记录保存在内存中，重启后会丢失，也可以改用 Redis 或 PostgreSQL。Telegram 可以自动为新对话创建话题。本例由机器人按需建话题，将常规聊天留给命令和设置。用户需要点一下才能进入新话题。

![功能与限制](../images/project_threads_llm/schema1.png)

## 启用话题 {: id="enable" }

打开 @BotFather 小程序，选择机器人，进入 **Bot Settings → Threads Settings**。打开两个开关，第一个启用话题，第二个让机器人负责管理话题。

![启用话题](../images/project_threads_llm/botfather_enable_threads.png)

## 调用模型 {: id="llm" }

从 `initial_version` 开始，把 GGUF 文件挂载到 llama.cpp 服务，并在 `settings.toml` 中填写以下地址。`llm` 是 Compose 服务名。通过分发器共享一个 `httpx.AsyncClient`，关闭机器人时释放客户端。先用 `/start` 测试一次普通请求，再启用流式输出。

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

![调用模型](../images/project_threads_llm/llm_response_simple.png)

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

## 对话历史 {: id="history" }

用 `(user_id, message_thread_id)` 作为存储键。在常规聊天中处理 `/new`，调用 `create_forum_topic`，再向返回的话题发送欢迎消息。每轮只保存一次问题和最终回答。先注册常规聊天的路由器，避免把无关消息传入模型。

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
