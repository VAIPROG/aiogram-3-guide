from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputRichMessage,
    Message,
)

router = Router(name="rich_edit")

CHECKLIST_BEFORE = """\
# Release checklist

Progress: **0 of 3**

- [ ] Run tests
- [ ] Update documentation
- [ ] Deploy the bot
"""

CHECKLIST_AFTER = """\
# Release checklist

Progress: **3 of 3** 🎉

- [x] Run tests
- [x] Update documentation
- [x] Deploy the bot
"""


@router.message(Command("sendrichedit"))
async def cmd_send_rich_edit(
        message: Message,
) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Complete all items",
            callback_data="complete_checklist",
        )
    ]])
    await message.answer_rich(
        rich_message=InputRichMessage(markdown=CHECKLIST_BEFORE),
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "complete_checklist")
async def on_complete_checklist(
        callback: CallbackQuery,
) -> None:
    await callback.message.edit_text(
        rich_message=InputRichMessage(markdown=CHECKLIST_AFTER),
    )
    await callback.answer()
