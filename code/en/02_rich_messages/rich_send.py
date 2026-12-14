from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_send")

REPORT_HTML = """\
<h1>Quarterly Report</h1>
<p>A small example of how <b>Rich Messages</b> preserve structure: here there are \
headings of different levels, a table, a formula, and a footnote<sup><a name="ref-1"></a><a href="#note-1">1</a></sup>.</p>
<h2>Key metrics</h2>
<table>
<tr><th align="left">Metric</th><th align="right">Before</th><th align="right">After</th></tr>
<tr><td align="left">MRR</td><td align="right">$35k</td><td align="right">$42k</td></tr>
<tr><td align="left">Active chats</td><td align="right">1 240</td><td align="right">1 510</td></tr>
<tr><td align="left">Disconnected bots</td><td align="right">12</td><td align="right">7</td></tr>
</table>
<h2>A bit of math</h2>
<p>We calculate growth using a simple formula:</p>
<tg-math-block>rate = (new - old) / old</tg-math-block>
<blockquote>This is a block quote. Inside it you can have <i>italics</i>, \
<code>code</code> and even a <tg-spoiler>spoiler</tg-spoiler>.</blockquote>

<footer><a name="note-1"></a><a href="#ref-1">1.</a>Numbers are fictional for example purposes and do not reflect real data. ↩️</footer>
"""


@router.message(Command("sendrich"))
async def cmd_send_rich(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=InputRichMessage(html=REPORT_HTML),
    )
