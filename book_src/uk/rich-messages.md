---
title: Розширені повідомлення
description: Розширені повідомлення
---

# Розширені повідомлення

!!! info ""
    Використовувана версія aiogram: 3.31.0

Багато років у Telegram існувало лише три способи форматування повідомлень: **plaintext**, тобто без форматування,
**HTML** та **Markdown** у двох варіантах, один із яких визнано застарілим. Коли планету охопив бум нейромереж, можливості 
прикрашання тексту в месенджері почали виглядати доволі скромно. ChatGPT генерує красиві таблиці, формули 
і списки зі сносками, а відобразити все це в Telegram без костилів неможливо. Розробники Bot API в оновленні 
Bot API 10.1 (червень 2026 р.) додали функцію під назвою Rich Messages, покликану вирішити цю проблему. 
У цій главі поговоримо про ці повідомлення, наскільки вони «розширені».

## Загальна інформація {: id="intro" }

Що ж таке «багаті повідомлення» (звучить крінжово, тож далі я буду називати їх англійською Rich Messages або RM)? 
Документація описує їх так:

 > Rich Messages призначені для сильно структурованих відповідей: звітів, відповідей від ШІ, 
> документації, технічних статей та іншого подібного складного контенту.
> Такі повідомлення підтримують як Rich Markdown, так і Rich HTML. 
> Rich Markdown використовує GitHub Flavored Markdown і може включати підтримувані 
> HTML-теги прямо в тому самому повідомленні. Rich HTML дає ботам більш точний контроль над ще більшою кількістю 
> можливостей форматування за допомогою спеціальних тегів.

 > Підтримувані стилі включають:  
> - Заголовки, абзаци, роздільники, списки та todo-списки.  
> - Вкладене inline-форматування, включно з жирним шрифтом, курсивом, підкресленням, закресленням, спойлером, кодом, нижнім і верхнім регістром.  
> - Таблиці з вирівнюванням, підписами, рамками, «смугастим» стилем, об'єднанням колонок та об'єднанням рядків.  
> - Медіаблоки для фотографій, відео та аудіофайлів, з підписами та вказанням авторства.  
> - Блокові цитати, виділені цитати, згортальні блоки details, якорі та посилання всередині документа.  
> - Примітки та текст, на який можна посилатися.  
> - Повна підтримка LaTeX, включно як inline-формул, так і блочних формул.  
> - Карти з координатами, колажі, слайдшоу та багато іншого.  

 > **Обмеження Rich Messages**. На Rich Messages діють такі обмеження:  
> - До **32768** UTF-8 символів у тексті розширеного повідомлення, включаючи альтернативний текст кастомних емодзі та вихідний код формули.  
> - До **500** блоків, включно з вкладеними блоками, елементами списків, елементами нумерованих списків, рядками таблиць, блоками цитат та блоками `details`.  
> - До **16** рівнів вкладеного форматування та блоків.  
> - До **50** медіа-вкладень загалом, включно з фотографіями, відео та аудіофайлами.  
> - До **20** колонок у таблиці.  

Виглядають RM справді круто. Якщо ще не бачили їх у дії, можете подивитися гарну демонстрацію в 
[документації](https://core.telegram.org/bots/features#advanced-formatting-options) або в 
офіційному демонстраційному боті [@richtextdemobot](https://telegram.dog/richtextdemobot).

## Відмінність від звичайних повідомлень {: id="rich-vs-regular" }

Rich Messages **не замінюють** старий добрий `sendMessage` з MarkdownV2 і HTML. 
Це два різні інструменти для різних завдань:

* **Звичайні повідомлення** (`sendMessage`) — це легкий формат для коротких текстів: підтверджень введення, реплік у діалозі, 
  пари рядків з жирним словом і посиланням. Тут також лишаються «ексклюзивні» можливості, як-от часткове цитування
  і пересилання цитати в інший чат.

* **Rich Messages** (`sendRichMessage`) — вдалий варіант, коли потрібно надіслати «складний» текст: звіт, документацію,
  довгу відповідь від нейромережі. Заголовки, таблиці, сноски, формули, згортальні блоки — усе те, заради чого раніше
  доводилося рендерити відповідь картинкою через PIL або робити ASCII-арт. Такі повідомлення за потреби можна
  й відредагувати — [нижче](#editing) подивимося, як саме.

Іншими словами: якщо вам потрібно надіслати просте і коротке «Готово ✅» — це `sendMessage`. 
Якщо вам потрібно надіслати структурований звіт з таблицями і сносками на половину екрана — це `sendRichMessage`.

У Rich Messages немає `parse_mode`. Укажіть рівно одне поле в `InputRichMessage` — `markdown`, `html` або [`blocks`](#blocks). З Bot API 10.2 третій варіант дає змогу скласти повідомлення з об’єктів Python.

## Як відправити Rich Message {: id="how-to-send" }

У Bot API за відправлення відповідає метод [sendRichMessage](https://core.telegram.org/bots/api#sendrichmessage),
а сам контент описується об'єктом [InputRichMessage](https://core.telegram.org/bots/api#inputrichmessage).

Приклад підготовки тексту в двох різних мовах розмітки:

```python
from aiogram.types import InputRichMessage

# Варіант з Markdown
md_content = InputRichMessage(markdown="# Заголовок\n\nПривіт, **світ**!")

# Варіант з HTML — те саме, але іншим синтаксисом
html_content = InputRichMessage(html="<h1>Заголовок</h1><p>Привіт, <b>світ</b>!</p>")
```

Далі цей об'єкт можна відправити або напряму через `bot.send_rich_message(...)`, або через звичні шорткати
у `Message`: `answer_rich()` і `reply_rich()`

Зберемо осмислений приклад, в якому задіяні заголовки різних рівнів, таблиця, формула та сноска. Цього разу
опишемо повідомлення через **Rich HTML** — для цього достатньо покласти текст у поле `html`. Текст опишемо
окремою константою:

```python title="bot/handlers/rich_send.py"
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
```

Що тут відбувається:

* Заголовки задаються звичними тегами `<h1>`…`<h6>`, абзаци — тегом `<p>`. 
* Примітка — справжня інтерактивна, працює в обох напрямках на якорях. 
У тексті маркер це `<sup>`, всередині якого якір `<a name="ref-1">` (точка повернення) і посилання 
`<a href="#note-1">1</a>` на текст примітки. У футері (пункт 5) все дзеркально. 
Тег `<a>` з атрибутом name задає якір, а `<a href="#name">` — посилання на нього всередині повідомлення
(з пустим `<a href="#">` посилання веде на початок).
* Таблиця — це тег `<table>` зі рядками `<tr>` і комірками `<td>`/`<th>` (заголовочні). 
Вирівнювання задається атрибутом `align` (`left`/`center`/`right`), а для вертикального є `valign`. 
Підтримуються також `colspan`/`rowspan`, рамки та «смугастий» стиль.
* Блочна формула — кастомний тег `<tg-math-block>`, всередині звичайний LaTeX. Telegram відрендерить формулу сам.
* Футер `<footer>` — тут живе текст примітки і зворотнє посилання ↩️ до маркера: якір `<a name="note-1">` 
дозволяє «перейти» вниз до примітки, а посилання `<a href="#ref-1">` повертає нагору. 
* Всередині `<blockquote>`, видно, що inline-теги (`<i>`, `<code>`, `<tg-spoiler>`) працюють і у вкладених блоках.
* Шорткат `answer_rich()` відправляє `InputRichMessage` у той самий чат. 
Оскільки ми заповнили поле `html`, Telegram трактує текст як Rich HTML.

Результат виглядає так: 

![Розширене повідомлення](../images/uk/rich-messages/sendrich_dark.png#only-dark){ width="460" }
![Розширене повідомлення](../images/uk/rich-messages/sendrich_light.png#only-light){ width="460" }

!!! warning "Не забувайте екранувати"
    Як і в звичайному HTML-форматуванні, символи `<`, `>` і `&`, які не є частиною тега, потрібно замінювати на
    `&lt;`, `&gt;` і `&amp;`. Інакше Telegram спробує прийняти частину тексту за тег і зламає розмітку.

!!! tip "Markdown і HTML можна поєднувати"
    Rich Markdown дозволяє вставляти підтримувані HTML-теги прямо всередину markdown-тексту. Це зручно, коли якийсь
    блок простіше виразити тегом, а основний текст хочеться тримати в markdown. А якщо потрібен повний контроль над усіма
    можливостями форматування — беріть цілком `html`-варіант, як ми зробили вище.
Telegram автоматично виділяє посилання, адреси електронної пошти, імена користувачів, хештеги, команди, номери телефонів і карток. Щоб команда на кшталт `/reset` у прикладі залишилась звичайним текстом, вимкніть розпізнавання для цього повідомлення.

```python
InputRichMessage(markdown="/reset", skip_entity_detection=True)
```

## Побудова з блоків {: id="blocks" }

Коли структура звіту залежить від даних, використайте `InputRichMessage(blocks=...)`. Виберіть одне поле з трьох — `blocks`, `html` або `markdown`. Для таблиці з рядків даних не доведеться склеювати рядки HTML та екранувати значення.

### Як влаштовані блоки {: id="blocks-basics" }

Клас сам задає `type`. Заголовок потребує `size` від 1 (найбільший) до 6. Значенням `RichText` може бути рядок, стилізований вузол або їх список. Елемент списку містить власні `blocks`. Кожна клітинка `RichBlockTableCell` потребує і `align`, і `valign`. Для підпису використайте `RichBlockCaption(text=..., credit=...)`. Telegram ігнорує підпис вкладеного медіафайла.

### Довідник блоків {: id="blocks-catalog" }

| Клас | Поля |
|---|---|
| `InputRichBlockParagraph` | `text` |
| `InputRichBlockSectionHeading` | `text`, `size` (1-6) |
| `InputRichBlockPreformatted` | `text`, `language` |
| `InputRichBlockList` | `items` |
| `InputRichBlockListItem` | `blocks`, `has_checkbox`, `is_checked`, `value`, `type` |
| `InputRichBlockTable` | `cells`, `is_bordered`, `is_striped`, `is_compact`, `caption` |
| `InputRichBlockBlockQuotation` | `blocks`, `credit` |
| `InputRichBlockPullQuotation` | `text`, `credit` |
| `InputRichBlockExpandableBlockQuotation` | `text`, `credit` |
| `InputRichBlockDetails` | `summary`, `blocks`, `is_open` |
| `InputRichBlockButtons` | `buttons` (1-8), `align` |
| `InputRichBlockDivider` | — |
| `InputRichBlockFooter` | `text` |
| `InputRichBlockAnchor` | `name` |
| `InputRichBlockMathematicalExpression` | `expression` |
| `InputRichBlockPhoto` / `Video` / `Animation` / `Audio` / `VoiceNote` | поле медіа + `caption` |
| `InputRichBlockDocument` | `document`, `caption` |
| `InputRichBlockCollage` / `InputRichBlockSlideshow` | `blocks`, `caption` |
| `InputRichBlockMap` | `location`, `zoom`, `width`, `height`, `caption` |
| `InputRichBlockThinking` | `text`, лише для [чернеток](#streaming) |
Для карт значення `zoom` становить від 0 до 24. Ширина й висота можуть бути від 0 до 10 000, їхня сума не перевищує 10 000, а співвідношення сторін — 20∶1. Для нумерації задайте кожному пункту `value` і тип позначки `type` (`a`, `A`, `i`, `I` або `1`). Розгортана цитата зберігає вміст у `text`, звичайна блокова цитата — у `blocks`.

### Квартальний звіт {: id="blocks-example" }

```python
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
```

## Кнопки всередині повідомлення {: id="buttons" }

З Bot API 10.3 можна вставити `RichTextButton` в абзац або згрупувати від 1 до 8 кнопок у `InputRichBlockButtons`. В HTML це `<tg-button>` і `<tg-button-row>`. Для кожної кнопки задайте одну дію. Лише callback-кнопки підтримують `style="link"`. Напис може містити звичайний текст, власні емодзі й дати. `DisabledButton()` залишає недоступну дію видимою.

Натискання callback-кнопки надсилає звичайний `CallbackQuery`. Неактивна кнопка не реагує на натискання. Поле `disabled` є і у звичайної кнопки `InlineKeyboardButton`.

```python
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
```

![Кнопки в розширеному повідомленні](../images/uk/rich-messages/rich_buttons_dark.png#only-dark){ loading=lazy }
![Кнопки в розширеному повідомленні](../images/uk/rich-messages/rich_buttons_light.png#only-light){ loading=lazy }

## Редагування Rich Messages {: id="editing" }

Навчилися відправляти, тепер про редагування. Окремого методу на кшталт `editRichMessage` у Bot API не додали:
натомість у [editMessageText](https://core.telegram.org/bots/api#editmessagetext) з'явився
аргумент `rich_message`. Аргументи `text` і `rich_message` взаємовиключні: потрібно передати рівно один з них.
У aiogram, відповідно, працює звичний шорткат `edit_text()`.

Зберемо маленький приклад: на команду `/sendrichedit` бот відправляє чек-лист релізу (todo-список — якраз одна з
«фішок» RM) з інлайн-кнопкою, а при натисканні на кнопку позначає всі пункти виконаними:

```python title="bot/handlers/rich_edit.py"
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
# Чек-лист релізу

Прогрес: **0 із 3**

- [ ] Прогнати тести
- [ ] Оновити документацію
- [ ] Задеплоїти бота
"""

CHECKLIST_AFTER = """\
# Чек-лист релізу

Прогрес: **3 із 3** 🎉

- [x] Прогнати тести
- [x] Оновити документацію
- [x] Задеплоїти бота
"""


@router.message(Command("sendrichedit"))
async def cmd_send_rich_edit(
        message: Message,
) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Виконати всі пункти",
            callback_data="complete_checklist",
        )
    ]])
    await message.answer_rich(                                    # [1]
        rich_message=InputRichMessage(markdown=CHECKLIST_BEFORE),
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "complete_checklist")
async def on_complete_checklist(
        callback: CallbackQuery,
) -> None:
    await callback.message.edit_text(                             # [2]
        rich_message=InputRichMessage(markdown=CHECKLIST_AFTER),  # [3]
    )
    await callback.answer()
```

Покроково:

1. Шорткат `answer_rich()` приймає `reply_markup` точно так само, як звичайний `answer()`: до розширеного повідомлення можна
   прикрутити будь-яку інлайн-клавіатуру.
2. Редагування — через знайомий, як у звичайних повідомленнях, `edit_text()`. А оскільки ми не передали `reply_markup`,
   після редагування кнопка зникне — усі пункти виконано, натискати більше нічого.
3. Замість аргумента `text` передаємо `rich_message` з новим вмістом — звичайний `InputRichMessage`, 
   точно такий самий, як при відправленні.

![Розширене повідомлення](../images/uk/rich-messages/sendrichedit_dark.png#only-dark){ width="500" }
![Розширене повідомлення](../images/uk/rich-messages/sendrichedit_light.png#only-light){ width="500" }

### Список завдань із блоків {: id="editing-blocks" }

Передайте номер наступного кроку в `callback_data`. Після кожного натискання оновлюйте список разом із клавіатурою. Коли завдання закінчаться, поверніть `None`, щоб прибрати клавіатуру.

```python
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputRichBlockList,
    InputRichBlockListItem,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    Message,
    RichTextBold,
)

router = Router(name="rich_edit_blocks")

TASKS = [
    "Запустити тести",
    "Оновити документацію",
    "Розгорнути бота",
]


def build_checklist(done: int) -> InputRichMessage:
    progress = ["Прогрес: ", RichTextBold(text=f"{done} з {len(TASKS)}")]
    if done >= len(TASKS):
        progress.append(" 🎉")

    return InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text="Список завдань до релізу", size=1),
        InputRichBlockParagraph(text=progress),
        InputRichBlockList(items=[
            InputRichBlockListItem(
                blocks=[InputRichBlockParagraph(text=task)],
                has_checkbox=True,
                is_checked=index < done,
            )
            for index, task in enumerate(TASKS)
        ]),
    ])


def build_keyboard(done: int) -> InlineKeyboardMarkup | None:
    if done >= len(TASKS):
        return None
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Виконати наступне завдання",
            callback_data=f"checklist:{done + 1}",
        )
    ]])


@router.message(Command("sendricheditblocks"))
async def cmd_send_rich_edit_blocks(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=build_checklist(0),
        reply_markup=build_keyboard(0),
    )


@router.callback_query(F.data.startswith("checklist:"))
async def on_checklist_step(
        callback: CallbackQuery,
) -> None:
    done = int(callback.data.split(":")[1])
    await callback.message.edit_text(
        rich_message=build_checklist(done),
        reply_markup=build_keyboard(done),
    )
    await callback.answer()
```

## Стрімінг через `sendRichMessageDraft` {: id="streaming" }

Поговоримо про стрімінг тексту. В одному з минулих оновлень додали `sendMessageDraft` для звичайних повідомлень, 
аналогічний метод існує і для розширених повідомлень. Взагалі, про стрімінг уже було достатньо докладно написано 
[в окремій замітці](../blog/posts/project_threads_llm.md#streaming), але варто повторити загальні принципи ще раз.

Стрімінг працює так:

* Метод показує користувачу **чернетку** — тимчасовий попередній перегляд повідомлення. Ця чернетка ефемерна: вона живе близько
  30 секунд і сама зникає, в історії чату не залишається.
* У чернетки є `draft_id` — ненульовий ідентифікатор. Усі оновлення з одним і тим самим `draft_id` Telegram анімує
  як плавну зміну тієї самої чернетки, без мерехтіння.
* Коли генерація завершена, чернетку потрібно «зафіксувати»: відправити готове повідомлення звичайним `sendRichMessage`.

```python title="bot/handlers/rich_stream.py"
import asyncio
from random import randint

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_stream")

# Остаточний текст, який ми будемо друкувати шматками.
FINAL_MARKDOWN = """\
# Що таке стрімінг чернетки

Метод `sendRichMessageDraft` показує користувачу **тимчасове прев'ю**
повідомлення, поки воно ще генерується — точно так само поводяться нейромережні
асистенти, які поступово друкують відповідь.

## Як це працює

- Чернетка **ефемерна**: вона живе близько 30 секунд і сама зникає.
- Всі оновлення з одним і тим же `draft_id` Telegram анімує як плавну правку.
- Щоб повідомлення лишилося в чаті назавжди, наприкінці потрібно відправити його
  звичайним `sendRichMessage`.
"""


def _build_chunks(text: str) -> list[str]:                        # [1]
    words = text.split(" ")
    chunks: list[str] = []
    step = 12
    for i in range(step, len(words), step):
        chunks.append(" ".join(words[:i]))
    chunks.append(text)
    return chunks

@router.message(Command("sendrichstream"))
async def cmd_send_rich_stream(
        message: Message,
        bot: Bot,
) -> None:
    # Генеруємо випадковий id чернетки
    draft_id = randint(1, 100_000_000)                            # [2]

    # Імітуємо початкову затримку перед «першим токеном»:
    # покажемо заглушку для порожнього тексту і почекаємо паузу в 2 секунди.
    await bot.send_rich_message_draft(                            # [3]
        chat_id=message.chat.id,
        draft_id=draft_id,
        rich_message=InputRichMessage(
            markdown="<tg-thinking>Думаю...</tg-thinking>"        # [4]
        ),
    )
    await asyncio.sleep(2.0)

    for chunk in _build_chunks(FINAL_MARKDOWN):
        await bot.send_rich_message_draft(
            chat_id=message.chat.id,
            draft_id=draft_id,
            rich_message=InputRichMessage(markdown=chunk),
        )
        await asyncio.sleep(0.7)                                  # [5]
    await message.answer_rich(                                    # [6]
        rich_message=InputRichMessage(markdown=FINAL_MARKDOWN),
    )
```

Пункт за пунктом:

1. В навчальних цілях ми ріжемо підсумковий текст на зростаючі префікси. У реальному боті на їхньому місці були б токени 
від LLM, які ви накопичуєте в буфер і періодично відправляєте як чернетку.
2. `draft_id` має бути ненульовим. Використаємо випадкове число як такий ідентифікатор.
3. Безпосередньо відправлення чергової частини. Зауважте, що метод повертає `True`/`False`, \
а не об'єкт `Message` — це ж не справжнє повідомлення, а прев'ю.
4. Заглушка, яку можна показувати, поки взагалі немає тексту. Красиво анімовано, до речі.
5. Невелика пауза між оновленнями, щоб не вийти на ліміти флуду. Підбирайте інтервал під своє навантаження.
6. Фінал: відправляємо повний текст звичайним `answer_rich()`. Це повідомлення вже залишиться в чаті.

!!! note "Не намагайтеся стрімити посимвольно"
    Кожен виклик `send_rich_message_draft` — це мережевий запит. Накопичіть розумний буфер (кілька слів або один рядок)
    і надсилайте попередній перегляд раз на кілька сотень мілісекунд, інакше Telegram швидко накладе на вас обмеження.

Як це виглядає «у дії» на відео:

![тип:відео](../images/rich-messages/streaming_dark.mp4)

### Зупинка генерації {: id="streaming-stop" }

Додайте цей код до прикладу стримінгу. У кожному запиті передавайте `can_stop=True`. Завдяки `keep_on_stop=True` чернетка ненадовго залишиться видимою. Знайдіть подію за `draft_id`, видаліть її у `finally` і надішліть останній фрагмент як звичайне повідомлення. Якщо задаєте `allowed_updates` вручну, додайте `stopped_message_generation`.

```python
from aiogram.types import MessageGenerationStopped

active_drafts: dict[int, asyncio.Event] = {}


@router.message(Command("sendrichstreamstop"))
async def cmd_send_rich_stream_stop(
        message: Message,
        bot: Bot,
) -> None:
    draft_id = randint(1, 100_000_000)
    stop_event = asyncio.Event()
    active_drafts[draft_id] = stop_event

    text = FINAL_MARKDOWN
    try:
        for chunk in _build_chunks(FINAL_MARKDOWN):
            await bot.send_rich_message_draft(
                chat_id=message.chat.id,
                draft_id=draft_id,
                rich_message=InputRichMessage(markdown=chunk),
                can_stop=True,
                keep_on_stop=True,
            )
            await asyncio.sleep(0.7)
            if stop_event.is_set():
                text = chunk
                break
    finally:
        active_drafts.pop(draft_id, None)

    await message.answer_rich(
        rich_message=InputRichMessage(markdown=text),
    )


@router.stopped_message_generation()
async def on_generation_stopped(
        event: MessageGenerationStopped,
) -> None:
    stop_event = active_drafts.get(event.draft_id)
    if stop_event is not None:
        stop_event.set()
```

## Медіафайли {: id="media" }

Для загальнодоступного зображення вкажіть у розмітці HTTPS-посилання. Щоб надіслати файл із диска або повторно використати відомий боту файл, скористайтеся [вкладеннями](#media-attach).

У Rich Markdown зображення записують як `![alt](URL "title")`. Telegram не показує текст у квадратних дужках. Щоб читач побачив підпис, напишіть його в лапках після URL.

```python title="bot/handlers/rich_media.py"
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_media")

GALLERY_MARKDOWN = """\
# Галерея HTTP-котиків

Кілька зображень у межах одного багатого повідомлення, у кожного — опис і підпис.

**204 No Content** — сервер успішно опрацював запит, але повертати в тілі відповіді нічого. Клієнт залишається на поточній сторінці і при необхідності оновлює дані за заголовками відповіді.

![](https://http.cat/images/204.jpg "HTTP 204 No Content")

**301 Moved Permanently** — запитуваний ресурс остаточно перемістився на нову адресу зі заголовка `Location`. Усі наступні запити й закладки варто направляти вже туди, а пошукові системи з часом оновлять посилання.

![](https://http.cat/images/301.jpg "HTTP 301 Moved Permanently")

**418 I'm a teapot** — жартівливий код з першоквітневого RFC 2324: сервер-чайник категорично відмовляється заварювати каву. У реальних API не використовується, але живе як улюблена пасхалка.

![](https://http.cat/images/418.jpg "HTTP 418 I am a Teapot")

Під галереєю можна спокійно продовжувати текст: заголовки, списки і все інше
працюють як зазвичай.
"""


@router.message(Command("sendrichmedia"))
async def cmd_send_rich_media(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=InputRichMessage(markdown=GALLERY_MARKDOWN),
    )
```

Верхня частина готового повідомлення на скріншоті:

![Розширене повідомлення](../images/rich-messages/sendrichmedia_dark.png#only-dark){ width="500" }
![Розширене повідомлення](../images/rich-messages/sendrichmedia_light.png#only-light){ width="500" }

!!! note "Колаж, слайд-шоу та інші медіа"
    Кілька зображень підряд — це базовий випадок. Для тонкого керування компонуванням у Rich HTML є окремі
    теги: `<photo>`, `<video>` і `<audio>` для одиночних медіа, а також кастомні `<tg-collage>` (колаж) і
    `<tg-slideshow>` (слайд-шоу), всередину яких вкладаються медіа-блоки. Переглянути рендеринг у живому режимі можна в
    [@richtextdemobot](https://telegram.dog/richtextdemobot).


### Локальні файли й `file_id` {: id="media-attach" }

З Bot API 10.2 ідентифікатор у посиланні `tg://photo`, `tg://video` або `tg://audio` має збігатися із записом у `media`. Дозволено від 1 до 64 латинських літер, цифр, дефісів або підкреслень. Для повторного надсилання замініть `FSInputFile(...)` на `file_id`, отриманий тим самим ботом.

Усі переклади використовують файли з теки `code/02_rich_messages/bot/assets`. У `rich_media.py` обчислимо шлях відносно самого модуля, щоб приклад працював із будь-якого робочого каталогу. Якщо копіюєте приклад в інший проєкт, укажіть в `ASSETS` власну теку. Залиште наявний роутер.

```python title="code/uk/02_rich_messages/rich_media.py"
from pathlib import Path
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    FSInputFile, InputMediaDocument, InputMediaPhoto, InputRichBlockDocument,
    InputRichMessage, InputRichMessageMedia, Message, RichBlockCaption,
)

ASSETS = Path(__file__).resolve().parents[2] / "02_rich_messages/bot/assets"
```

```python
@router.message(Command("sendrichmediafile"))
async def send_logo(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://photo?id=logo "Логотип")',
        media=[InputRichMessageMedia(
            id="logo", media=InputMediaPhoto(media=FSInputFile(ASSETS / "logo.png")),
        )],
    ))
```

Кожен `file_id` прив’язаний до конкретного бота. Надішліть боту фото, а у відповідь на нього — `/sendrichmediafileid`. Обробник вибере найбільший доступний розмір фото. Посилання залишиться таким самим, як у [прикладі із завантаженням](#media-attach).

```python
@router.message(Command("sendrichmediafileid"))
async def reuse_photo(message: Message):
    source = message.reply_to_message
    if source is None or not source.photo:
        await message.answer("Надішліть /sendrichmediafileid у відповідь на фото.")
        return
    photo = InputMediaPhoto(media=source.photo[-1].file_id)
    await message.answer_rich(rich_message=InputRichMessage(
        markdown="![](tg://photo?id=logo)",
        media=[InputRichMessageMedia(id="logo", media=photo)],
    ))
```

Посилання `tg://photo?id=logo` позначає місце для фото. Відповідний елемент `media` визначає, звідки взяти файл. В одному шаблоні можна використовувати локальний файл, загальнодоступну URL-адресу або `file_id` Telegram. За `file_unique_id` можна впізнати той самий файл у різних ботів, але надіслати його за цим ідентифікатором не вийде. Докладніше в [розділі про надсилання файлів](messages-media.md#uploading-media).

### Документи {: id="media-document" }

Для загальнодоступного документа в Markdown достатньо `![](https://telegram.org/example/document.zip "Опис змін")`. Для локального PDF вставте в шаблон `tg://document?id=notes`, а у вкладенні вкажіть `id="notes"`. В HTML обгорніть `<tg-document>` разом із підписом у `<figure>`.

```python
@router.message(Command("sendrichdoc"))
async def send_notes(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://document?id=notes "Зміни у версії 4.2.0")',
        media=[InputRichMessageMedia(
            id="notes",
            media=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        )],
    ))
```

```html
<figure>
  <tg-document src="https://telegram.org/example/document.zip"></tg-document>
  <figcaption>Зміни у версії 4.2.0</figcaption>
</figure>
```

У режимі блоків підпис належить `InputRichBlockDocument`. Telegram ігнорує підпис вкладеного `InputMediaDocument`. Передайте готовий блок у списку `blocks`. Узгоджувати ідентифікатори вже не потрібно.

```python
@router.message(Command("sendrichdocblocks"))
async def send_notes_blocks(message: Message):
    document = InputRichBlockDocument(
        document=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        caption=RichBlockCaption(text="Зміни у версії 4.2.0"),
    )
    await message.answer_rich(rich_message=InputRichMessage(blocks=[document]))
```

Надішліть `/sendrichdoc`, а потім `/sendrichdocblocks`. Обидві відповіді мають містити той самий PDF з однаковим підписом. Якщо видно лише файл, перевірте, де ви вказали `caption`.

## Як перехопити та розібрати Rich Message {: id="parsing" }

Окрім відправки Rich Messages, потрібно навчитися їх приймати та «розуміти». Тим паче, що одними з перших, 
хто опанував новий тип повідомлень, стали спамери. У класі [Message](https://core.telegram.org/bots/api#message)
з'явилося нове поле `rich_message` типу [RichMessage](https://core.telegram.org/bots/api#richmessage). Воно заповнюється,
коли боту надходить RM.

Влаштований `RichMessage` просто: це список блоків (`blocks`). Кожен блок має спільне поле `type` (`heading`, `paragraph`,
`table`, `list`, `photo`, `slideshow`, `collage`, `footer` тощо), а текстові блоки несуть у поле `text` дерево об'єктів
`RichText`. Це дерево може бути рядком, списком вузлів або стилізованим вузлом (жирний, курсив...), всередині якого знову
лежить `RichText`. Щоб витягти з нього «чистий» текст, зручно написати маленьку рекурсивну функцію:

```python title="bot/handlers/rich_parse.py"
from collections import Counter

from aiogram import F, Router
from aiogram.types import Message

router = Router(name="rich_parse")


def flatten_text(node) -> str:
    if node is None:
        return ""
    if isinstance(node, str):                                     # [1]
        return node
    if isinstance(node, list):                                    # [2]
        return "".join(flatten_text(item) for item in node)
    # У кастомних емодзі немає вкладеного text, натомість є альтернативний текст
    if getattr(node, "type", None) == "custom_emoji":             # [3]
        return node.alternative_text
    if getattr(node, "type", None) == "button":
        return flatten_text(node.button.text)
    return flatten_text(getattr(node, "text", None))              # [4]


@router.message(F.rich_message)                                   # [5]
async def on_rich_message(
        message: Message,
) -> None:
    blocks = message.rich_message.blocks

    stats = "\n".join(f"• {block.type}" for block in blocks)      # [6]

    headings = [                                                  # [7]
        flatten_text(block.text)
        for block in blocks
        if block.type == "heading"
    ]

    table = next((b for b in blocks if b.type == "table"), None)  # [8]

    lines = [
        f"Rich Message з {len(blocks)} блоків.",
        f"Склад: {stats}",
    ]
    if headings:
        toc = "\n".join(f"• {title}" for title in headings)
        lines.append(f"\nЗаголовки:\n{toc}")
    if table is not None:
        first_row = " | ".join(flatten_text(cell.text) for cell in table.cells[0])
        lines.append(f"\nПерший рядок таблиці: {first_row}")

    await message.answer("\n".join(lines))
```

Розберемо ключові місця:

1. Базовий випадок рекурсії: якщо вузол — звичайний рядок, повертаємо його як є.
2. Якщо вузол — список, з'єднуємо результати обходу кожного елемента.
3. У кастомного емодзі немає вкладеного `text`, натомість є `alternative_text` — беремо його.
4. У всіх інших випадках це стилізований вузол: спускаємося в його поле `text` ще на рівень глибше.
5. Магічний фільтр `F.rich_message` спрацьовує лише якщо у вхідного повідомлення заповнене поле `rich_message`. 
   Так ми ловимо саме багаті повідомлення і не заважаємо командам.
6. Збираємо блоки в порядку їх появи.
7. Збираємо всі заголовки в зміст. Одночасно видно, як `flatten_text` витягує текст із заголовка, 
   навіть якщо він обгорнутий у курсив або жирний.
8. Якщо всередині є таблиця, дістаємо її перший рядок. Комірки лежать в `table.cells` як список списків (`рядки → клітинки`),
   а текст комірки — знову дерево RichText.

Якщо переслати боту його власний приклад із HTTP-котиками, то ви повинні побачити таке повідомлення:

```
Rich Message із 9 блоків.
Склад:
• heading
• paragraph
• paragraph
• photo
• paragraph
• photo
• paragraph
• photo
• paragraph

Заголовки:
• Галерея HTTP-котиків
```


## Висновок {: id="conclusion" }

Rich Messages — це давно назрілий відповідь Telegram на епоху нейромереж і повсюдного використання Markdown.
У цій главі ми навчилися надсилати такі повідомлення (через `markdown`/`html`), редагувати їх, розбирати вхідні 
по блоках і стримити відповіді через ефемерні чернетки. За кадром залишилося ще багато блоків — карти, згортані `details`,
аудіо та відео, блочні формули — але принцип скрізь один і той самий, тож, озброївшись основами, решту ви опануєте
за [документацією](https://core.telegram.org/bots/api#inputrichmessage) та [демо-ботом](https://telegram.dog/richtextdemobot).