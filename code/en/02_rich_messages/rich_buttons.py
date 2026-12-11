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
        InputRichBlockSectionHeading(text=f"Release {RELEASE}", size=1),
        InputRichBlockParagraph(text=[
            "Tests passed. Release notes are ready. It’s Friday, 17:45.",
            " You can ",
            RichTextButton(button=RichMessageButton(
                text="copy the version",
                copy_text=CopyTextButton(text=RELEASE),
            )),
            " and choose an action below.",
        ]),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="Deploy",
                    style="danger",
                    callback_data="release:deploy",
                ),
                RichMessageButton(
                    text="Wait until Monday",
                    style="success",
                    callback_data="release:postpone",
                ),
            ],
            align="center",
        ),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="Release notes",
                    style="primary",
                    url="https://github.com/aiogram/aiogram/releases",
                ),
                RichMessageButton(
                    text="Help",
                    style="link",
                    callback_data="release:help",
                ),
                RichMessageButton(
                    text="Roll back",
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
        "release:deploy": "The on-call engineer has been notified.",
        "release:postpone": "Enjoy the weekend!",
        "release:help": "A regular CallbackQuery matched F.data.",
    }
    await callback.answer(answers[callback.data], show_alert=True)
