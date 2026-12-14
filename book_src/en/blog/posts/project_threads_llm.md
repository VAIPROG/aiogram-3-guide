---
title: "An AI bot with conversation topics"
date: 2026-02-17
draft: false
slug: topics-and-llm
---

Bot API 9.3 and 9.4 brought topics to private bot chats. We’ll use aiogram 3.25.0 to keep a separate conversation with a local language model in each topic, then stream its answer into Telegram.

<!-- more -->

This is a condensed walkthrough. Follow the [Russian article](https://mastergroosha.github.io/aiogram-3-guide/blog/2026/02/topics-and-llm/) for intermediate versions of each file. The [project directory](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code/project_threads_llm) contains the starter and finished bots.

## Capabilities and limits {: id="limits" }

The example runs Qwen2.5-7B-Instruct locally using about 7–8 GB of RAM. Chat history lives in memory and disappears on restart. You could move it to Redis or PostgreSQL. Telegram can create a topic for every new conversation automatically. Here the bot creates topics on demand, leaving General for commands and settings. Users need to tap the new topic to enter it.

![Capabilities and limits](../images/project_threads_llm/schema1.png)

## Enabling topics {: id="enable" }

Open the @BotFather Mini App, select your bot and go to **Bot Settings → Threads Settings**. Enable both switches. The first enables topics, the second lets the bot manage them.

![Enabling topics](../images/project_threads_llm/botfather_enable_threads.png)

## Calling the model {: id="llm" }

Start from `initial_version`. Mount the GGUF model in the llama.cpp service and put the following endpoint in `settings.toml`. Within Compose, `llm` is the service name. Reuse one `httpx.AsyncClient` through the dispatcher and close it at shutdown. Test a single request from `/start` before enabling streaming.

```toml
[llm]
url = "http://llm:8080/v1/chat/completions"
```

![Calling the model](../images/project_threads_llm/llm_response_simple.png)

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

## Conversation history {: id="history" }

Use the pair `(user_id, message_thread_id)` as a storage key. Handle `/new` in General, call `create_forum_topic` and send a welcome message to the returned thread. Store the user’s question and the final assistant reply once per turn. Register the General router first so that unrelated messages stay out of the model’s context.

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

Give each persona a system prompt. Show the choices as inline buttons and encode the choice with `ChoosePromptFactory`. Keep the selection in the topic’s state. Handle the callback before the general text handler, then prepend the selected system message to the history sent to the model.

![type:video](../images/project_threads_llm/personas_demo.mp4)

## Naming a conversation {: id="title" }

Start `update_topic_title` as a background task on the first message. Ask for a plain title of at most 128 characters. Strip whitespace, check for an empty result and call `edit_forum_topic` with the same chat and thread IDs.

![Naming a conversation](../images/project_threads_llm/topic_auto_rename.png)

## Renaming and favorites {: id="favorite" }

Use `/rename_topic New title` to override the generated name. Check `command.args` before editing. The `/favorite` command changes the icon via `icon_custom_emoji_id`. Register both commands before the handler that sends text to the model.

![Renaming and favorites](../images/project_threads_llm/rename_and_favorite.png)
