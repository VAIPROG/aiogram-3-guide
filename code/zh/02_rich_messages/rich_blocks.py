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
    ("活跃聊天", "1 240", "1 510"),
    ("离线机器人", "12", "7"),
]


def build_metrics_table() -> InputRichBlockTable:
    header = [
        RichBlockTableCell(text="指标", align="left", valign="middle", is_header=True),
        RichBlockTableCell(text="之前", align="right", valign="middle", is_header=True),
        RichBlockTableCell(text="之后", align="right", valign="middle", is_header=True),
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
        InputRichBlockSectionHeading(text="季度报告", size=1),
        InputRichBlockParagraph(text=[
            "与此命令相同的报告：",
            RichTextCode(text="/sendrich"),
            "，使用",
            RichTextBold(text="内容块"),
            "，无需标签和转义",
            RichTextSuperscript(text=[
                RichTextAnchor(name="ref-1"),
                RichTextAnchorLink(text="1", anchor_name="note-1"),
            ]),
            ".",
        ]),
        InputRichBlockSectionHeading(text="关键指标", size=2),
        build_metrics_table(),
        InputRichBlockSectionHeading(text="计算方法", size=2),
        InputRichBlockParagraph(text="增长率公式如下："),
        InputRichBlockMathematicalExpression(
            expression="rate = (new - old) / old",
        ),
        InputRichBlockBlockQuotation(
            blocks=[
                InputRichBlockParagraph(text=[
                    "引文中可以包含",
                    RichTextItalic(text="斜体"),
                    ", ",
                    RichTextCode(text="代码"),
                    "，甚至",
                    RichTextSpoiler(text="剧透"),
                    ".",
                ]),
            ],
            credit="分析团队",
        ),
        InputRichBlockDivider(),
        InputRichBlockFooter(text=[
            "1. 数据仅供演示。",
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
