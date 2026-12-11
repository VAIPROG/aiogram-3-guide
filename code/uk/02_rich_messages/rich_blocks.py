from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    InputRichBlockBlockQuotation,
    InputRichBlockDivider,
    InputRichBlockFooter,
    InputRichBlockMathematicalExpression,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichBlockTable,
    InputRichMessage,
    Message,
    RichBlockTableCell,
    RichTextAnchor,
    RichTextAnchorLink,
    RichTextBold,
    RichTextCode,
    RichTextItalic,
    RichTextSpoiler,
    RichTextSuperscript,
)

router = Router(name="rich_blocks")

METRICS = [
    ("MRR", "$35k", "$42k"),
    ("Активні чати", "1 240", "1 510"),
    ("Недоступні боти", "12", "7"),
]


def build_metrics_table() -> InputRichBlockTable:
    header = [
        RichBlockTableCell(text="Показник", align="left", valign="middle", is_header=True),
        RichBlockTableCell(text="Було", align="right", valign="middle", is_header=True),
        RichBlockTableCell(text="Стало", align="right", valign="middle", is_header=True),
    ]
    rows = [
        [
            RichBlockTableCell(text=name, align="left", valign="middle"),
            RichBlockTableCell(text=before, align="right", valign="middle"),
            RichBlockTableCell(text=after, align="right", valign="middle"),
        ]
        for name, before, after in METRICS
    ]
    return InputRichBlockTable(
        cells=[header, *rows],
        is_bordered=True,
        is_striped=True,
        is_compact=True,
    )


def build_report() -> InputRichMessage:
    return InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text="Квартальний звіт", size=1),
        InputRichBlockParagraph(text=[
            "Звіт із ",
            RichTextCode(text="/sendrich"),
            " побудовано з ",
            RichTextBold(text="блоків"),
            " без тегів та екранування",
            RichTextSuperscript(text=[
                RichTextAnchor(name="ref-1"),
                RichTextAnchorLink(text="1", anchor_name="note-1"),
            ]),
            ".",
        ]),
        InputRichBlockSectionHeading(text="Основні показники", size=2),
        build_metrics_table(),
        InputRichBlockSectionHeading(text="Розрахунок", size=2),
        InputRichBlockParagraph(text="Приріст обчислюємо за формулою:"),
        InputRichBlockMathematicalExpression(
            expression="rate = (new - old) / old",
        ),
        InputRichBlockBlockQuotation(
            blocks=[
                InputRichBlockParagraph(text=[
                    "У цитаті можна використати ",
                    RichTextItalic(text="курсив"),
                    ", ",
                    RichTextCode(text="код"),
                    " і навіть ",
                    RichTextSpoiler(text="спойлер"),
                    ".",
                ]),
            ],
            credit="Відділ аналітики",
        ),
        InputRichBlockDivider(),
        InputRichBlockFooter(text=[
            "1. Умовні дані. ",
            RichTextAnchor(name="note-1"),
            RichTextAnchorLink(text="↩️", anchor_name="ref-1"),
        ]),
    ])


@router.message(Command("sendrichblocks"))
async def cmd_send_rich_blocks(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=build_report(),
    )
