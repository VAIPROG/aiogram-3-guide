---
title: Текстові повідомлення
---

# Текстові повідомлення

У прикладах використано aiogram 3.30.0.

Більшість розмов починається з `/start`. Розберімо, як бот вибирає обробник, відповідає та зберігає форматування. Використаємо HTML і MarkdownV2. Звичайний Markdown застарів. Для [Rich Messages](rich-messages.md) є окремий розділ.

## Отримання тексту {: id="text" }

Декоратор `@router.message()` спрацьовує також на фото й наліпки. Додайте `F.text`, щоб приймати текст. Порівняння з рядком перевіряє весь текст. Першим реєструйте найточніший фільтр, бо після першого збігу пошук припиняється.

```python
from datetime import datetime
from aiogram import F, Router
from aiogram.types import Message

router = Router()

@router.message(F.text == "Дата")
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))

@router.message(F.text == "Час")
async def current_time(message: Message):
    await message.answer(datetime.now().strftime("%H:%M"))
```

![Дата й час](../images/uk/messages/date_and_time_dark.png#only-dark){ loading=lazy }
![Дата й час](../images/uk/messages/date_and_time_light.png#only-light){ loading=lazy }

Бот показує час за годинником і часовим поясом сервера. Надішліть `дата` замість `Дата`. Перевірка на рівність враховує регістр. Щоб приймати обидва варіанти, замініть попередній обробник дати наведеним нижче. Два декоратори над однією функцією означають «або».

```python
@router.message(F.text == "Дата")
@router.message(F.text == "дата")
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))
```

Для `ДАТА` та змішаного регістру підійде `F.text.casefold() == "дата"` або регулярний вираз. Прапорець `(?i)` вимикає перевірку регістру, а завдяки прив’язці до початку й кінця рядка фраза `яка дата` не пройде.

```python
@router.message(F.text.regexp(r"(?i)^дата$"))
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))
```

Фільтри через кому мають спрацювати одночасно. Цей обробник приймає текст лише з чату `123456`. Підставте свій ідентифікатор і зареєструйте обробник після тих, у яких умови вужчі.

```python
@router.message(F.text, F.chat.id == 123456)
async def text_from_one_chat(message: Message):
    await message.answer(message.text, parse_mode=None)
```

## Команди {: id="commands" }

Команда Telegram починається зі скісної риски й містить до 32 латинських літер, цифр або підкреслень. У групі фільтр `Command` розпізнає `/start@your_bot` та пропускає команди для інших ботів.

```python
from aiogram.filters import Command, CommandObject, CommandStart

@router.message(CommandStart(deep_link=False))
async def start(message: Message):
    await message.answer("Вітаю!")
```

??? warning "Перше повідомлення може бути іншою командою"
    Додайте `/help` до опису бота й натисніть цю команду, перш ніж натиснути «Розпочати». Бот спочатку отримає `/help`. Якщо ви створюєте запис про користувача лише в обробнику `/start`, обробник довідки його не знайде. Перевіряйте наявність запису там, де він потрібен.

## Команди та їх аргументи {: id="commands-args" }

Telegram [надає](https://core.telegram.org/bots/features#inputs) користувачам безліч способів введення 
інформації. Одним з них є команди: ключові слова, що починаються зі слеша, наприклад, `/new` або `/ban`. 
Іноді бот може бути спроектований так, щоб чекати після самої команди якісь _аргументи_, типу `/ban 2d` або 
`/set_timer 2h Нагадай про зустріч`. У складі aiogram є фільтр `Command()`, який спрощує життя розробнику.
Реалізуємо останній приклад у коді:

```python
@router.message(Command("set_timer"))
async def cmd_set_timer(
        message: Message,
        command: CommandObject
):
    # Якщо не передані ніякі аргументи, то
    # command.args буде None
    if command.args is None:
        await message.answer(
            "Помилка: не передані аргументи"
        )
        return
    # Намагаємось розділити аргументи на дві частини по першому пробілу
    try:
        delay_time, text_to_send = command.args.split(" ", maxsplit=1)
    # Якщо вийшло менше двох частин, вилетить ValueError
    except ValueError:
        await message.answer(
            "Помилка: неправильний формат команди. Приклад:\n"
            "/set_timer 2h Нагадай про зустріч"
        )
        return
    await message.answer(
        "Таймер додано!\n"
        f"Час: {delay_time}\n"
        f"Текст: {text_to_send}",
        parse_mode=None
    )
```

Обробник лише розділяє аргументи й надсилає їх у відповідь. Він не планує нагадування. Завдяки `parse_mode=None` Telegram покаже текст дослівно, навіть якщо в ньому є HTML-теги.

Спробуємо передати команду з різними аргументами (або взагалі без них) та перевірити реакцію:

![Аргументи команд](../images/ru/messages/command_args.png)

З командами може виникнути невелика проблема в групах: Telegram автоматично підсвічує команди, що починаються 
зі слеша, через що часом трапляється от таке (дякую моїм дорогим підписникам за допомогу у створенні скриншота):

![Флуд командами](../images/ru/messages/commands_flood.png)

## Власні префікси {: id="prefixes" }

Щоб цього уникнути, можна змусити бота реагувати на команди з іншими префіксами. Вони не будуть підсвічуватися і 
потребуватимуть повністю ручного введення, тому самі оцінюйте корисність такого підходу.

```python
@router.message(Command("custom1", prefix="%"))
async def cmd_custom1(message: Message):
    await message.answer("Я бачу команду!")


# Команда custom2 приймає обидва префікси, / та !.
@router.message(Command("custom2", prefix="/!"))
async def cmd_custom2(message: Message):
    await message.answer("Я бачу і цю команду!")
```

![Відповіді на %custom1 та !custom2](../images/uk/messages/custom_prefixes_dark.png#only-dark){ loading=lazy }
![Відповіді на %custom1 та !custom2](../images/uk/messages/custom_prefixes_light.png#only-light){ loading=lazy }

Проблема кастомних префіксів у групах тільки в тому, що боти-неадміни з увімкненим Privacy Mode (за замовчуванням) можуть 
не побачити такі команди через [особливості](https://core.telegram.org/bots/faq#what-messages-will-my-bot-get) 
логіки сервера. Найчастіший use-case — боти-модератори груп, які вже є адміністраторами.

## Глибокі посилання {: id="deeplinks" }

### Обробка посилання {: id="handling" }

Якщо перейти за `https://t.me/your_bot?start=help` й натиснути «Старт», бот отримає `/start help`. Зареєструйте цей обробник перед загальним обробником старту. Обидва способи виклику відкривають ту саму довідку.

```python
import re
from aiogram.filters import CommandStart, CommandObject

@router.message(Command("help"))
@router.message(CommandStart(deep_link=True, magic=F.args == "help"))
async def help_message(message: Message):
    await message.answer("/start /help")

@router.message(CommandStart(
    deep_link=True,
    magic=F.args.regexp(re.compile(r"^secretfile_(?P<file_id>[0-9]{1,6})$"))
))
async def file_request(message: Message, command: CommandObject):
    await message.answer(command.magic_result["file_id"])
```

![type:video](../images/messages_text/deeplinks_demo.mp4)

### Створення посилань {: id="generating" }

Параметр старту містить до 64 символів із набору `A-Z`, `a-z`, `0-9`, `_` і `-`. Для інших символів задайте `encode=True` та декодуйте через `CommandStart(deep_link=True, deep_link_encoded=True)`. Результат буде в `command.args`.

```python
from aiogram.utils.deep_linking import create_start_link

async def file_link(bot):
    return await create_start_link(bot, "secretfile_42")
```

Пробіл у рядку `Розділ 2` не можна передати в параметрі запуску напряму. З параметром `encode=True` [aiogram](https://docs.aiogram.dev/en/latest/utils/deep_linking.html) кодує текст у форматі URL-safe Base64. Обмеження у 64 символи діє після кодування. Спробуйте цей обробник окремо або зареєструйте його після обробників звичайних параметрів на кшталт `help`.

```python
from aiogram import html
from aiogram.filters import CommandObject, CommandStart
from aiogram.utils.deep_linking import create_start_link

async def chapter_link(bot):
    return await create_start_link(bot, "Розділ 2", encode=True)

@router.message(CommandStart(deep_link=True, deep_link_encoded=True))
async def start_encoded_deeplink(message: Message, command: CommandObject):
    await message.answer(html.quote(command.args), parse_mode="HTML")
```

### Групи й мінізастосунки {: id="groups" }

Функція `create_startgroup_link()` через `startgroup` дає вибрати групу й надіслати `/start@your_bot payload`. Функція `create_startapp_link()` передає `startapp` мінізастосунку. Параметр можна ввести вручну. Перед надсиланням файла перевірте права доступу. Для запрошень перевірте, чи користувач новий і чи не запросив сам себе.

У [довіднику Telegram](https://core.telegram.org/api/links) описано посилання, що відкривають чати, дописи та інші екрани застосунку.

## Надсилання тексту {: id="sending" }

Метод [sendMessage](https://core.telegram.org/bots/api#sendmessage) приймає ідентифікатор чату й текст. Надішліть `/answer_and_reply`. Усі три повідомлення з’являться в тому самому чаті, але лише друге цитуватиме команду. Методи `answer()` і `reply()` беруть ідентифікатор чату з отриманого повідомлення. У `bot.send_message()` ви вказуєте `chat_id` самостійно, тому можете надіслати текст і в інший чат, де боту дозволено писати.

```python
@router.message(Command("answer_and_reply"))
async def send(message: Message):
    await message.answer("1")
    await message.reply("2")
    await message.bot.send_message(chat_id=message.chat.id, text="3")
```

Як відповісти на власне повідомлення бота? Збережіть об’єкт `Message`, який повертає `answer()`, і викличте `first.reply()`. Надішліть `/reply_demo` та натисніть цитату в другому повідомленні. Telegram перейде до першого.

```python
@router.message(Command("reply_demo"))
async def reply_demo(message: Message):
    first = await message.answer("Це нове повідомлення.")
    await first.reply("Це відповідь на перше повідомлення.")
    await message.bot.send_message(chat_id=message.chat.id, text="Ідентифікатор чату вказано явно.")
```

![Друге повідомлення цитує перше повідомлення бота](../images/uk/messages/reply_demo_dark.png#only-dark){ loading=lazy }
![Друге повідомлення цитує перше повідомлення бота](../images/uk/messages/reply_demo_light.png#only-light){ loading=lazy }

## Форматований вивід {: id="formatting-options" }

Параметр `parse_mode` визначає, як Telegram оброблятиме розмітку. Під час створення бота виберемо HTML за замовчуванням. Об’єкт `config` візьмемо з [першого розділу](quickstart.md). Завдяки фільтру `F.text` команда `/formatting` спрацює лише в текстовому повідомленні. Без нього обробник міг би спрацювати й для фото з цією командою в підписі.

```python
from aiogram import Bot, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

bot = Bot(
    token=config.bot_token.get_secret_value(),
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
```

```python
@router.message(F.text, Command("formatting"))
async def any_message(message: Message):
    await message.answer("Привіт, <b>світе</b>!", parse_mode=ParseMode.HTML)
    await message.answer(r"Привіт, *світе*\!", parse_mode=ParseMode.MARKDOWN_V2)
    await message.answer("Повідомлення з <u>HTML розміткою</u>")
    await message.answer("Повідомлення без <s>будь-якої розмітки</s>", parse_mode=None)
```

![Два привітання з жирним текстом, підкреслення й видимі теги](../images/uk/messages/formatting_dark.png#only-dark){ loading=lazy }
![Два привітання з жирним текстом, підкреслення й видимі теги](../images/uk/messages/formatting_light.png#only-light){ loading=lazy }

Перші два привітання виглядають однаково. В HTML жирний шрифт задає тег `<b>`, а в MarkdownV2 — зірочки. У MarkdownV2 перед `!` ставимо зворотну скісну риску. Префікс `r` зберігає її в рядку. Третій виклик успадковує HTML, тому частину тексту підкреслено. В останньому виклику `parse_mode=None` вимикає розбір розмітки, тож теги `<s>` видно в повідомленні.

## Екранування введення {: id="input-escaping" }

Часто трапляються ситуації, коли остаточний текст повідомлення бота наперед невідомий 
і формується виходячи з деяких зовнішніх даних: ім'я користувача, його введення тощо. 
Напишемо хендлер на команду `/hello`, який буде привітати користувача за його повним іменем
(`first_name + last_name`), наприклад: «Привіт, Іван Іванов»:

```python
from aiogram.filters import Command, CommandObject

@router.message(Command("hello"))
async def cmd_hello(message: Message):
    await message.answer(
        f"Привіт, <b>{message.from_user.full_name}</b>",
        parse_mode=ParseMode.HTML
    )
```

І здається все добре, бот вітає користувачів:

![Робота команди /hello](../images/ru/messages/cmd_hello_before.png)

Але тут приходить юзер з іменем &lt;Славик777&gt; і бот мовчить! А в логах видно наступне:
`aiogram.exceptions.TelegramBadRequest: Telegram server says - Bad Request: can't parse entities: 
Unsupported start tag "Славик777" at byte offset 7`

Упс, у нас стоїть режим форматування HTML, і Telegram намагається спарсити &lt;Славик777&gt; як HTML-тег. Що ж. 
Але у цієї проблеми є кілька рішень. Перше: екранувати передаючи значення.

```python
from aiogram import html
from aiogram.filters import Command, CommandObject

@router.message(Command("hello"))
async def cmd_hello(message: Message):
    await message.answer(
        f"Привіт, {html.bold(html.quote(message.from_user.full_name))}",
        parse_mode=ParseMode.HTML
    )
```

Друге трохи складніше, але більш просунуте: скористатися спеціальним інструментом, який буде 
збирати окремо текст і окремо інформацію про те, які його куски повинні бути відформатовані.

```python
from aiogram.filters import Command, CommandObject
from aiogram.utils.formatting import Text, Bold

@router.message(Command("hello2"))
async def cmd_hello2(message: Message):
    content = Text(
        "Вітаю, ",
        Bold(message.from_user.full_name)
    )
    await message.answer(
        **content.as_kwargs()
    )
```

У прикладі вище конструкція `**content.as_kwargs()` повернула аргументи `text`, `entities`, `parse_mode` і 
підставить їх у виклик `answer()`.

![Робота команди /hello після виправлень](../images/ru/messages/cmd_hello_after.png)

Згаданий інструмент форматування досить комплексний, 
[офіційна документація](https://docs.aiogram.dev/en/latest/utils/formatting.html) демонструє зручне відображення 
складних конструкцій, наприклад:

```python
from aiogram.filters import Command, CommandObject
from aiogram.utils.formatting import (
    Bold, as_list, as_marked_section, as_key_value, HashTag
)

@router.message(Command("advanced_formatting"))
async def cmd_advanced_formatting(message: Message):
    content = as_list(
        as_marked_section(
            Bold("Success:"),
            "Test 1",
            "Test 3",
            "Test 4",
            marker="✅ ",
        ),
        as_marked_section(
            Bold("Failed:"),
            "Test 2",
            marker="❌ ",
        ),
        as_marked_section(
            Bold("Summary:"),
            as_key_value("Total", 4),
            as_key_value("Success", 3),
            as_key_value("Failed", 1),
            marker="  ",
        ),
        HashTag("#test"),
        sep="\n\n",
    )
    await message.answer(**content.as_kwargs())
```

![Просунутий приклад](../images/ru/messages/advanced_example.png)

!!! info ""
    Докладніше про різні способи форматування та підтримувані теги можна дізнатися 
    [у документації Bot API](https://core.telegram.org/bots/api#formatting-options).

## Збереження форматування {: id="keep-formatting" }

Уявимо, що бот повинен отримати форматований текст від користувача і додати туди щось 
своє, наприклад, мітку часу. Напишемо простий код:

```python
from datetime import datetime
from aiogram import html

@router.message(F.text)
async def echo_with_time(message: Message):
    time_now = datetime.now().strftime('%H:%M')
    added_text = html.underline(f"Створено о {time_now}")
    await message.answer(f"{message.text}\n\n{added_text}", parse_mode="HTML")
```

![Доданий текст (невдала спроба)](../images/ru/messages/keep_formatting_bad.png)

У першій відповіді зникло форматування, бо `message.text` містить звичайний текст. Якщо вставити введені користувачем `<b>` чи `&` безпосередньо в HTML, Telegram може змінити вигляд повідомлення або повернути помилку. Замініть обробник наведеним нижче. Властивість `message.html_text` відновлює форматування й екранує службові символи. Для MarkdownV2 використайте `message.md_text`, виберіть відповідний режим і оформте позначку часу в MarkdownV2.

```python
@router.message(F.text)
async def echo_with_time(message: Message):
    time_now = datetime.now().strftime('%H:%M')
    added_text = html.underline(f"Створено о {time_now}")
    await message.answer(f"{message.html_text}\n\n{added_text}", parse_mode="HTML")
```

![Доданий текст (успіх)](../images/ru/messages/keep_formatting_good.png)

## Робота з entities {: id="message-entities" }

Telegram позначає фрагменти [повідомлення](https://core.telegram.org/bots/api#message) об’єктами [MessageEntity](https://core.telegram.org/bots/api#messageentity). Для видимої URL-адреси, електронної адреси чи рядкового коду такий об’єкт містить початкову позицію й довжину фрагмента. Для посилання з підписом (`text_link`) адреса зберігається в `item.url`, а з тексту ви дістанете підпис.

!!! info "Чому в документації згадано UTF-8?"
    Bot API передає JSON у кодуванні UTF-8. До обробника потрапляє вже декодований рядок Python. Python рахує кодові точки Unicode, а Telegram вимірює `offset` і `length` у кодових одиницях UTF-16. Кожен із двох емодзі нижче займає дві одиниці UTF-16, пробіл додає ще одну. Тому початок посилання в Telegram має зміщення 5, а в Python індекс 3.

```python
from aiogram.types import MessageEntity

text = "😀🚀 https://example.org"
url = MessageEntity(type="url", offset=5, length=19)
assert text.index("https") == 3
assert text[url.offset:url.offset + url.length] == "tps://example.org"
assert url.extract_from(text) == "https://example.org"
```

Передайте в `extract_from()` увесь рядок. Обробник зберігає останній знайдений фрагмент кожного типу. Якщо фрагмента немає, побачите `<N/A>`. Для підписів до медіа використовуйте `message.caption_entities` разом із `message.caption`.

```python
@router.message(F.text)
async def extract_data(message: Message):
    data = {
        "url": "<N/A>",
        "email": "<N/A>",
        "code": "<N/A>"
    }
    entities = message.entities or []
    for item in entities:
        if item.type in data.keys():
            # Неправильно
            # data[item.type] = message.text[item.offset : item.offset+item.length]
            # Правильно
            data[item.type] = item.extract_from(message.text)
    await message.reply(
        "Ось що я знайшов:\n"
        f"URL: {html.quote(data['url'])}\n"
        f"E-mail: {html.quote(data['email'])}\n"
        f"Код: {html.quote(data['code'])}",
        parse_mode="HTML",
    )
```

![Парсинг entities](../images/ru/messages/parse_entities.png)

## Попередній перегляд посилань {: id="link-previews" }

Зазвичай при відправці текстового повідомлення з посиланнями Telegram намагається знайти та показати попередній перегляд першого за порядком посилання. 
Це поведінка можна налаштувати на свій розсуд, передавши як аргумент `link_preview_options` методу `send_message()` 
об'єкт `LinkPreviewOptions`:

```python
# Новий імпорт
from aiogram.types import LinkPreviewOptions

@router.message(Command("links"))
async def cmd_links(message: Message):
    links_text = (
        "https://nplus1.ru/news/2024/05/23/voyager-1-science-data"
        "\n"
        "https://t.me/telegram"
    )
    # Посилання вимкнено
    options_1 = LinkPreviewOptions(is_disabled=True)
    await message.answer(
        f"Немає попереднього перегляду посилань\n{links_text}",
        link_preview_options=options_1
    )

    # -------------------- #

    # Малий попередній перегляд
    # Для використання prefer_small_media обов'язково вказувати ще й url
    options_2 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_small_media=True
    )
    await message.answer(
        f"Малий попередній перегляд\n{links_text}",
        link_preview_options=options_2
    )

    # -------------------- #

    # Великий попередній перегляд
    # Для використання prefer_large_media обов'язково вказувати ще й url
    options_3 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_large_media=True
    )
    await message.answer(
        f"Великий попередній перегляд\n{links_text}",
        link_preview_options=options_3
    )

    # -------------------- #

    # Можна поєднувати: малий попередній перегляд і розташування над текстом
    options_4 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_small_media=True,
        show_above_text=True
    )
    await message.answer(
        f"Малий попередній перегляд над текстом\n{links_text}",
        link_preview_options=options_4
    )

    # -------------------- #

    # Можна обрати, яке посилання буде використовуватися для попереднього перегляду,
    options_5 = LinkPreviewOptions(
        url="https://t.me/telegram"
    )
    await message.answer(
        f"Попередній перегляд не першого посилання\n{links_text}",
        link_preview_options=options_5
    )
```

Результат: 
![Приклади попередніх переглядів посилань](../images/ru/messages/link_preview_options.png)

Також деякі параметри попереднього перегляду можна вказати за замовчуванням у `DefaultBotProperties`, про що розповідалось 
на початку глави.

## Бонус: приховуємо посилання в тексті {: id="bonus" }

Трапляються ситуації, коли хочеться відправити довге повідомлення з картинкою, але ліміт на підписи до медіафайлів становить 
всього 1024 символи проти 4096 у звичайному текстовому, а вставляти внизу посилання на медіа — виглядає деякрасиво.  
Для вирішення цієї проблеми ще багато років тому придумали підхід зі «прихованими посиланнями» в HTML-розітці. Суть у тому, що 
можна помістити посилання в [пробіл нульової ширини](http://www.fileformat.info/info/unicode/char/200b/index.htm) і вставити 
всю цю конструкцію на початок повідомлення. Для спостерігача у повідомленні немає нічого лишнього, а сервер Telegram все бачить і чесно 
додає попередній перегляд.  
Розробники aiogram для цього навіть зробили спеціальний допоміжний метод `hide_link()`:
```python
# новий імпорт!
from aiogram.types import LinkPreviewOptions
from aiogram.utils.markdown import hide_link

@router.message(Command("hidden_link"))
async def cmd_hidden_link(message: Message):
    await message.answer(
        f"{hide_link('https://telegra.ph/file/562a512448876923e28c3.png')}"
        f"Документація Telegram: *існує*\n"
        f"Користувачі: *не читають документацію*\n"
        f"Груша:"
    )


@router.message(Command("hidden_link2"))
async def cmd_hidden_link2(message: Message):
    preview = LinkPreviewOptions(
        url="https://images.meme-arsenal.com/486c03d2bb9d2ef7588f8f16c282579a.jpg",
        prefer_large_media=True,
    )
    await message.answer("Знову оновлення Bot API!", link_preview_options=preview)
```

У команді `/hidden_link2` адресу задає `LinkPreviewOptions`. У самому повідомленні залишається лише підпис. Для довгої статті з ілюстраціями скористайтеся [Rich Messages](rich-messages.md).

![Зображення з прихованим посиланням](../images/ru/messages/hidden_link.png)

А за допомогою LinkPreviewOptions (див. вище) можна зробити медіафайл сверху з довгою підписом в 4096 символів нижче.

На цьому все. До наступних глав!  
<s><small>Ставте лайки, підписуйтесь, тисніть дзвіночок</small></s>
