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
        InputRichBlockSectionHeading(text=f"Реліз {RELEASE}", size=1),
        InputRichBlockParagraph(text=[
            "Тести пройдено. Опис змін готовий. П’ятниця, 17:45.",
            " Номер версії можна ",
            RichTextButton(button=RichMessageButton(
                text="скопіювати одним дотиком",
                copy_text=CopyTextButton(text=RELEASE),
            )),
            " й вибрати дію нижче.",
        ]),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="Розгорнути",
                    style="danger",
                    callback_data="release:deploy",
                ),
                RichMessageButton(
                    text="До понеділка",
                    style="success",
                    callback_data="release:postpone",
                ),
            ],
            align="center",
        ),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="Опис змін",
                    style="primary",
                    url="https://github.com/aiogram/aiogram/releases",
                ),
                RichMessageButton(
                    text="Довідка",
                    style="link",
                    callback_data="release:help",
                ),
                RichMessageButton(
                    text="Відкотити",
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
        "release:deploy": "Чергового попереджено.",
        "release:postpone": "Гарних вихідних!",
        "release:help": "Звичайний CallbackQuery пройшов фільтр F.data.",
    }
    await callback.answer(answers[callback.data], show_alert=True)
