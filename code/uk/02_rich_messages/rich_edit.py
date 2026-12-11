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
# Чек-лист релізу

Прогрес: **0 із 3**

- [ ] Прогнати тести
- [ ] Оновити документацію
- [ ] Задеплоїти бота
"""

CHECKLIST_AFTER = """\
# Чек-лист релізу

Прогрес: **3 із 3** 🎉

- [x] Прогнати тести
- [x] Оновити документацію
- [x] Задеплоїти бота
"""


@router.message(Command("sendrichedit"))
async def cmd_send_rich_edit(
        message: Message,
) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Виконати всі пункти",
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
