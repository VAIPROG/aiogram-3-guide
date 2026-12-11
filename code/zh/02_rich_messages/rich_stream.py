import asyncio
from random import randint

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_stream")

# 我们将分块打印的最终文本。
FINAL_MARKDOWN = """\
# 什么是草稿的流式输出

方法 `sendRichMessageDraft` 在消息仍在生成时向用户显示**临时预览**
—— 就像逐步输出回复的神经网络助手一样。

## 工作原理

- 草稿是**短暂的**：它存在大约 30 秒并会自动消失。
- 所有具有相同 `draft_id` 的更新，Telegram 会将其动画化为平滑的编辑。
- 要让消息永久保留在聊天中，最后需要用普通的 `sendRichMessage` 发送它。
"""


def _build_chunks(text: str) -> list[str]:
    words = text.split(" ")
    chunks: list[str] = []
    step = 12
    for i in range(step, len(words), step):
        chunks.append(" ".join(words[:i]))
    chunks.append(text)
    return chunks

@router.message(Command("sendrichstream"))
async def cmd_send_rich_stream(
        message: Message,
        bot: Bot,
) -> None:
    # 生成随机草稿 ID
    draft_id = randint(1, 100_000_000)

    # 模拟在“第一个标记”到来之前的初始延迟：
    # 显示空文本的占位符并等待 2 秒。
    await bot.send_rich_message_draft(
        chat_id=message.chat.id,
        draft_id=draft_id,
        rich_message=InputRichMessage(
            markdown="<tg-thinking>思考中...</tg-thinking>"
        ),
    )
    await asyncio.sleep(2.0)

    for chunk in _build_chunks(FINAL_MARKDOWN):
        await bot.send_rich_message_draft(
            chat_id=message.chat.id,
            draft_id=draft_id,
            rich_message=InputRichMessage(markdown=chunk),
        )
        await asyncio.sleep(0.7)
    await message.answer_rich(
        rich_message=InputRichMessage(markdown=FINAL_MARKDOWN),
    )

from aiogram.types import MessageGenerationStopped

active_drafts: dict[int, asyncio.Event] = {}


@router.message(Command("sendrichstreamstop"))
async def cmd_send_rich_stream_stop(
        message: Message,
        bot: Bot,
) -> None:
    draft_id = randint(1, 100_000_000)
    stop_event = asyncio.Event()
    active_drafts[draft_id] = stop_event

    text = FINAL_MARKDOWN
    try:
        for chunk in _build_chunks(FINAL_MARKDOWN):
            await bot.send_rich_message_draft(
                chat_id=message.chat.id,
                draft_id=draft_id,
                rich_message=InputRichMessage(markdown=chunk),
                can_stop=True,
                keep_on_stop=True,
            )
            await asyncio.sleep(0.7)
            if stop_event.is_set():
                text = chunk
                break
    finally:
        active_drafts.pop(draft_id, None)

    await message.answer_rich(
        rich_message=InputRichMessage(markdown=text),
    )


@router.stopped_message_generation()
async def on_generation_stopped(
        event: MessageGenerationStopped,
) -> None:
    stop_event = active_drafts.get(event.draft_id)
    if stop_event is not None:
        stop_event.set()
