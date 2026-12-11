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
# 发布检查表

进度: **0 / 3**

- [ ] 运行测试
- [ ] 更新文档
- [ ] 部署机器人
"""

CHECKLIST_AFTER = """\
# 发布检查表

进度: **3 / 3** 🎉

- [x] 运行测试
- [x] 更新文档
- [x] 部署机器人
"""


@router.message(Command("sendrichedit"))
async def cmd_send_rich_edit(
        message: Message,
) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="完成所有项目",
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
