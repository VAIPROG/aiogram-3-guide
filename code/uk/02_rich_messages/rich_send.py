from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_send")

REPORT_HTML = """\
<h1>Звіт за квартал</h1>
<p>Невеликий приклад того, як <b>Rich Messages</b> зберігають структуру: тут є \
заголовки різного рівня, таблиця, формула і примітка<sup><a name="ref-1"></a><a href="#note-1">1</a></sup>.</p>
<h2>Ключові метрики</h2>
<table>
<tr><th align="left">Метрика</th><th align="right">Було</th><th align="right">Стало</th></tr>
<tr><td align="left">MRR</td><td align="right">$35k</td><td align="right">$42k</td></tr>
<tr><td align="left">Активні чати</td><td align="right">1 240</td><td align="right">1 510</td></tr>
<tr><td align="left">Відключені боти</td><td align="right">12</td><td align="right">7</td></tr>
</table>
<h2>Трохи математики</h2>
<p>Приріст рахуємо за простою формулою:</p>
<tg-math-block>rate = (new - old) / old</tg-math-block>
<blockquote>Це блочна цитата. У ній можна містити <i>курсив</i>, \
<code>код</code> і навіть <tg-spoiler>спойлер</tg-spoiler>.</blockquote>

<footer><a name="note-1"></a><a href="#ref-1">1.</a>Цифри вигадані для прикладу і нічого не відображають. ↩️</footer>
"""


@router.message(Command("sendrich"))
async def cmd_send_rich(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=InputRichMessage(html=REPORT_HTML),
    )
