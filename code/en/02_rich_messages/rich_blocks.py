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
    ("Active chats", "1 240", "1 510"),
    ("Offline bots", "12", "7"),
]


def build_metrics_table() -> InputRichBlockTable:
    header = [
        RichBlockTableCell(text="Metric", align="left", valign="middle", is_header=True),
        RichBlockTableCell(text="Before", align="right", valign="middle", is_header=True),
        RichBlockTableCell(text="After", align="right", valign="middle", is_header=True),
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
        InputRichBlockSectionHeading(text="Quarterly report", size=1),
        InputRichBlockParagraph(text=[
            "The report from ",
            RichTextCode(text="/sendrich"),
            " built with ",
            RichTextBold(text="blocks"),
            " without tags or escaping",
            RichTextSuperscript(text=[
                RichTextAnchor(name="ref-1"),
                RichTextAnchorLink(text="1", anchor_name="note-1"),
            ]),
            ".",
        ]),
        InputRichBlockSectionHeading(text="Key metrics", size=2),
        build_metrics_table(),
        InputRichBlockSectionHeading(text="The calculation", size=2),
        InputRichBlockParagraph(text="Use this formula for growth:"),
        InputRichBlockMathematicalExpression(
            expression="rate = (new - old) / old",
        ),
        InputRichBlockBlockQuotation(
            blocks=[
                InputRichBlockParagraph(text=[
                    "A quotation can contain ",
                    RichTextItalic(text="italics"),
                    ", ",
                    RichTextCode(text="code"),
                    " and even a ",
                    RichTextSpoiler(text="spoiler"),
                    ".",
                ]),
            ],
            credit="Analytics team",
        ),
        InputRichBlockDivider(),
        InputRichBlockFooter(text=[
            "1. Sample data. ",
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
