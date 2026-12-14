from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    CopyTextButton,
    DisabledButton,
    InputRichBlockButtons,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    Message,
    RichMessageButton,
    RichTextButton,
)

router = Router(name="rich_buttons")

RELEASE = "v4.2.0"


def build_release_card() -> InputRichMessage:
    return InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text=f"版本{RELEASE}", size=1),
        InputRichBlockParagraph(text=[
            "测试通过，更新日志已写好。现在是周五 17:45。",
            "你可以",
            RichTextButton(button=RichMessageButton(
                text="复制版本号",
                copy_text=CopyTextButton(text=RELEASE),
            )),
            "，然后选择下方的操作。",
        ]),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="部署",
                    style="danger",
                    callback_data="release:deploy",
                ),
                RichMessageButton(
                    text="等到周一",
                    style="success",
                    callback_data="release:postpone",
                ),
            ],
            align="center",
        ),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="更新日志",
                    style="primary",
                    url="https://github.com/aiogram/aiogram/releases",
                ),
                RichMessageButton(
                    text="帮助",
                    style="link",
                    callback_data="release:help",
                ),
                RichMessageButton(
                    text="回滚",
                    disabled=DisabledButton(),
                ),
            ],
            align="left",
        ),
    ])


@router.message(Command("sendrichbuttons"))
async def cmd_send_rich_buttons(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=build_release_card(),
    )


@router.callback_query(F.data.startswith("release:"))
async def on_release_button(
        callback: CallbackQuery,
) -> None:
    answers = {
        "release:deploy": "已通知值班工程师。",
        "release:postpone": "周末愉快！",
        "release:help": "普通的 CallbackQuery 匹配了 F.data。",
    }
    await callback.answer(answers[callback.data], show_alert=True)
