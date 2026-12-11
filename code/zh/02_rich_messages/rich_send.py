from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_send")

REPORT_HTML = """\
<h1>季度报告</h1>
<p>这是一个小示例，展示了 <b>Rich Messages</b> 如何保持结构：这里有 \
标题各个层级、表格、公式和脚注<sup><a name="ref-1"></a><a href="#note-1">1</a></sup>.</p>
<h2>关键指标</h2>
<table>
<tr><th align="left">指标</th><th align="right">之前</th><th align="right">之后</th></tr>
<tr><td align="left">MRR</td><td align="right">$35k</td><td align="right">$42k</td></tr>
<tr><td align="left">活跃聊天</td><td align="right">1 240</td><td align="right">1 510</td></tr>
<tr><td align="left">掉线的机器人</td><td align="right">12</td><td align="right">7</td></tr>
</table>
<h2>一些数学</h2>
<p>增长按简单公式计算：</p>
<tg-math-block>rate = (new - old) / old</tg-math-block>
<blockquote>这是一个块引用。在其中可以包含 <i>斜体</i>、 \
<code>代码</code> 和甚至 <tg-spoiler>剧透</tg-spoiler>.</blockquote>

<footer><a name="note-1"></a><a href="#ref-1">1.</a>这些数字为示例虚构，不代表任何真实情况。 ↩️</footer>
"""


@router.message(Command("sendrich"))
async def cmd_send_rich(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=InputRichMessage(html=REPORT_HTML),
    )
