import asyncio
from random import randint

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_stream")

# Остаточний текст, який ми будемо друкувати шматками.
FINAL_MARKDOWN = """\
# Що таке стрімінг чернетки

Метод `sendRichMessageDraft` показує користувачу **тимчасове прев'ю**
повідомлення, поки воно ще генерується — точно так само поводяться нейромережні
асистенти, які поступово друкують відповідь.

## Як це працює

- Чернетка **ефемерна**: вона живе близько 30 секунд і сама зникає.
- Всі оновлення з одним і тим же `draft_id` Telegram анімує як плавну правку.
- Щоб повідомлення лишилося в чаті назавжди, наприкінці потрібно відправити його
  звичайним `sendRichMessage`.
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
    # Генеруємо випадковий id чернетки
    draft_id = randint(1, 100_000_000)

    # Імітуємо початкову затримку перед «першим токеном»:
    # покажемо заглушку для порожнього тексту і почекаємо паузу в 2 секунди.
    await bot.send_rich_message_draft(
        chat_id=message.chat.id,
        draft_id=draft_id,
        rich_message=InputRichMessage(
            markdown="<tg-thinking>Думаю...</tg-thinking>"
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
