---
title: Text messages
---

# Text messages

Examples use aiogram 3.30.0.

Most conversations start with `/start`. Let’s see how a bot picks a handler, sends a reply and preserves formatting. We’ll use HTML and MarkdownV2. The original Markdown mode is obsolete. [Rich Messages](rich-messages.md) have their own chapter.

## Receiving text {: id="text" }

A bare `@router.message()` also matches photos and stickers. Add `F.text` to require text. Compare it with a string to match the whole message. The first matching handler wins, so register specific filters first.

```python
from datetime import datetime
from aiogram import F, Router
from aiogram.types import Message

router = Router()

@router.message(F.text == "Date")
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))

@router.message(F.text == "Time")
async def current_time(message: Message):
    await message.answer(datetime.now().strftime("%H:%M"))
```

![Date and time](../images/messages_text/date_and_time_dark.png#only-dark){ loading=lazy }
![Date and time](../images/messages_text/date_and_time_light.png#only-light){ loading=lazy }

Stack two decorators on one function for OR. For case-insensitive matching use `F.text.casefold() == "date"`. Filters separated by commas mean AND, so `@router.message(F.text, F.chat.id == 123456)` accepts text only from that chat.

## Commands {: id="commands" }

Telegram commands start with a slash and contain up to 32 Latin letters, digits or underscores. In groups, a command can include the bot’s username. The `Command` filter understands `/start@your_bot` and skips commands for other bots.

```python
from aiogram.filters import Command, CommandObject, CommandStart

@router.message(CommandStart(deep_link=False))
async def start(message: Message):
    await message.answer("Hello!")
```

??? warning "The first message might be another command"
    Add `/help` to the bot’s description and tap it before pressing Start. The bot receives `/help` first. If you create a user record only in the `/start` handler, the help handler won’t find it. Check for a record wherever you need one.

## Commands and Their Arguments {: id="commands-args" }

Telegram [provides](https://core.telegram.org/bots/features#inputs) 
users with many ways to input information. 
One of them is commands: keywords that start with a slash, such as `/new` or `/ban`. 
Sometimes, a bot can be designed to expect some _arguments_ after the command itself, 
like `/ban 2d` or `/set_timer 20h This is delayed message`. 
The aiogram library includes a `Command()` filter, which makes developers' lives easier. 
Let's implement the last example in code:


```python
@router.message(Command("set_timer"))
async def cmd_set_timer(
        message: Message,
        command: CommandObject
):
    # If no arguments are passed,
    # command.args will be None
    if command.args is None:
        await message.answer(
            "Error: no arguments passed"
        )
        return
    # Try to split the arguments into two parts by the first encountered space
    try:
        delay_time, text_to_send = command.args.split(" ", maxsplit=1)
    # If less than two parts are obtained, a ValueError will be raised
    except ValueError:
        await message.answer(
            "Error: incorrect command format. Example:\n"
            "/set_timer <time> <message>"
        )
        return
    await message.answer(
        "Timer added!\n"
        f"Time: {delay_time}\n"
        f"Text: {text_to_send}"
    )
```

Let's try passing the command with different arguments (or without any) and check the reaction:

![Command Arguments](../images/en/messages/command_args.png)

There may be a minor issue with commands in groups: 
Telegram automatically highlights commands that start with a slash, 
which can sometimes result in situations like this (thanks to my dear subscribers for helping create the screenshot):


![Command Flood](../images/en/messages/commands_flood.png)

## Custom prefixes {: id="prefixes" }

To avoid this, you can make the bot respond to commands with different prefixes. 
These will not be highlighted and will require manual input, 
so evaluate the usefulness of this approach yourself.

```python
@router.message(Command("custom1", prefix="%"))
async def cmd_custom1(message: Message):
    await message.answer("I see the command!")


# Both /custom2 and !custom2 match this filter.
@router.message(Command("custom2", prefix="/!"))
async def cmd_custom2(message: Message):
    await message.answer("I see this one too!")
```

![Replies to %custom1 and !custom2](../images/en/messages/custom_prefixes_dark.png#only-dark){ loading=lazy }
![Replies to %custom1 and !custom2](../images/en/messages/custom_prefixes_light.png#only-light){ loading=lazy }

The issue with custom prefixes in groups is that non-admin bots with Privacy Mode enabled 
(by default) may not see such commands due to [server logic](https://core.telegram.org/bots/faq#what-messages-will-my-bot-get). 
The most common use case is group moderation bots that are already administrators.

## Deep links {: id="deeplinks" }

### Handling a link {: id="handling" }

Opening `https://t.me/your_bot?start=help` and pressing Start sends `/start help`. Register this handler before the generic start handler. Both entry points below open the same help text.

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

### Generating links {: id="generating" }

A start parameter allows up to 64 characters from `A-Z`, `a-z`, `0-9`, `_` and `-`. Use `encode=True` for other characters and decode with `CommandStart(deep_link=True, deep_link_encoded=True)`. The decoded value is in `command.args`.

```python
from aiogram.utils.deep_linking import create_start_link

async def file_link(bot):
    return await create_start_link(bot, "secretfile_42")
```

The space in `Chapter 2` cannot go into a start parameter directly. With `encode=True`, [aiogram](https://docs.aiogram.dev/en/latest/utils/deep_linking.html) converts the text to URL-safe Base64. The 64-character limit applies after encoding. Try this handler on its own, or register it after handlers for plain payloads such as `help`.

```python
from aiogram import html
from aiogram.filters import CommandObject, CommandStart
from aiogram.utils.deep_linking import create_start_link

async def chapter_link(bot):
    return await create_start_link(bot, "Chapter 2", encode=True)

@router.message(CommandStart(deep_link=True, deep_link_encoded=True))
async def start_encoded_deeplink(message: Message, command: CommandObject):
    await message.answer(html.quote(command.args), parse_mode="HTML")
```

### Groups and Mini Apps {: id="groups" }

`create_startgroup_link()` uses `startgroup` to select a group and send `/start@your_bot payload`. `create_startapp_link()` passes `startapp` to a Mini App. Anyone can type a payload manually. Check access before sending a file. For referrals, verify the user is new and didn’t invite themselves.

See [Telegram’s client link reference](https://core.telegram.org/api/links) for links that open chats, posts and other screens.

## Sending text {: id="sending" }

`answer()` sends to the current chat. `reply()` also quotes the incoming message. With `bot.send_message()` you choose the destination explicitly.

```python
@router.message(Command("answer_and_reply"))
async def send(message: Message):
    await message.answer("1")
    await message.reply("2")
    await message.bot.send_message(chat_id=message.chat.id, text="3")
```

![Sending and replying](../images/messages_text/answer_and_reply_dark.png#only-dark){ loading=lazy }
![Sending and replying](../images/messages_text/answer_and_reply_light.png#only-light){ loading=lazy }

## Formatted Output {: id="formatting-options" }

The choice of formatting when sending messages is determined by the `parse_mode` argument, for example:
```python
from aiogram import F
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
from aiogram.enums import ParseMode

# If you don't specify the F.text filter,
# then the handler will even trigger on an image with the caption /test
@router.message(F.text, Command("formatting"))
async def any_message(message: Message):
    await message.answer(
        "Hello, <b>world</b>!", 
        parse_mode=ParseMode.HTML
    )
    await message.answer(
        r"Hello, *world*\!",
        parse_mode=ParseMode.MARKDOWN_V2
    )
```

![Hello world with different formatting](../images/en/messages/l02_1.png)

If a particular formatting is used throughout the bot, specifying the `parse_mode` argument each time can be quite cumbersome. 
Fortunately, in aiogram, you can set default bot parameters. To do this, create a `DefaultBotProperties` object 
and pass the required settings into it:

```python
from aiogram.client.default import DefaultBotProperties

bot = Bot(
    token="123:abcxyz",
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
        # there are many other interesting settings here
    )
)

# somewhere in a function...
await message.answer("Message with <u>HTML markup</u>")
# to explicitly disable formatting in a specific request, 
# pass parse_mode=None
await message.answer(
    "Message without <s>any markup</s>", 
    parse_mode=None
)
```

![Default formatting type setting](../images/en/messages/l02_2.png)

## Input Escaping {: id="input-escaping" }

It's not uncommon for situations to arise where the final text of a bot's message is unknown in advance 
and is formed based on some external data: the user's name, their input, etc. 
Let’s write a handler for the `/hello` command that will greet the user by their full name 
(`first_name + last_name`), for example: “Hello, Ivan Ivanov”:

```python
from aiogram.filters import Command, CommandObject

@router.message(Command("hello"))
async def cmd_hello(message: Message):
    await message.answer(
        f"Hello, <b>{message.from_user.full_name}</b>",
        parse_mode=ParseMode.HTML
    )
```

And it seems all good, the bot greets users:

![The /hello command in action](../images/en/messages/cmd_hello_before.png)
![The /hello command in action with user Ivan Ivanov](../images/en/messages/cmd_hello_ivan_before.png)

But then comes a user with the name &lt;Slavik777&gt; and the bot remains silent! And the logs show the following:
`aiogram.exceptions.TelegramBadRequest: Telegram server says - Bad Request: can't parse entities: 
Unsupported start tag "Slavik777" at byte offset 7`

Oops, we have the HTML formatting mode set, and Telegram tries to parse &lt;Slavik777&gt; as an HTML tag. That’s not good. 
But there are several solutions to this problem. The first one: escape the passed values.

```python
from aiogram import html
from aiogram.filters import Command, CommandObject

@router.message(Command("hello"))
async def cmd_hello(message: Message):
    await message.answer(
        f"Hello, {html.bold(html.quote(message.from_user.full_name))}",
        parse_mode=ParseMode.HTML
    )
```

The second one is a bit more complicated but more advanced: use a special tool that will 
collect the text and information on which parts of it should be formatted separately.

```python
from aiogram.filters import Command, CommandObject
from aiogram.utils.formatting import Text, Bold

@router.message(Command("hello2"))
async def cmd_hello2(message: Message):
    content = Text(
        "Hello, ",
        Bold(message.from_user.full_name)
    )
    await message.answer(
        **content.as_kwargs()
    )
```

In the example above, the `**content.as_kwargs()` construction will return the arguments `text`, `entities`, `parse_mode`, and 
substitute them in the call to `answer()`.

![The /hello command in action after fix](../images/en/messages/cmd_hello_after.png)

The mentioned formatting tool is quite complex, 
[the official documentation](https://docs.aiogram.dev/en/latest/utils/formatting.html) demonstrates convenient display 
of complex constructs, for example:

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

![Advanced example](../images/en/messages/advanced_example.png)

!!! info ""
    You can learn more about the different formatting methods and supported tags 
    [in the Bot API documentation](https://core.telegram.org/bots/api#formatting-options).

## Preserving Formatting {: id="keep-formatting" }

Let's imagine that a bot needs to receive formatted text from a user and add something of its own, such as a timestamp. We'll write a simple code snippet:

```python
# New import!
from datetime import datetime

@router.message(F.text)
async def echo_with_time(message: Message):
    # Get the current time in the local PC timezone
    time_now = datetime.now().strftime('%H:%M')
    # Create underlined text
    added_text = html.underline(f"Created at {time_now}")
    # Send a new message with the added text
    await message.answer(f"{message.text}\n\n{added_text}", parse_mode="HTML")
```

![Added text (unsuccessful attempt)](../images/en/messages/keep_formatting_bad.png)

Hmm, something went wrong. 
Why did the formatting of the original message get messed up? 
This happens because `message.text` returns plain text without any formatting. 
To get the text in the desired format, 
let's use alternative properties: `message.html_text` or `message.md_text`. 
For now, we'll use the first option. 
Let's replace `message.text` with `message.html_text` in the example above, 
and we'll get the correct result:

![Added text (success)](../images/en/messages/keep_formatting_good.png)

## Working with Entities {: id="message-entities" }

Telegram significantly simplifies the life of developers by preprocessing user messages 
on its side. For example, some entities, like e-mail, phone number, username, etc., can 
be extracted directly from the [Message](https://core.telegram.org/bots/api#message) object 
and the `entities` field, which contains an array of 
[MessageEntity](https://core.telegram.org/bots/api#messageentity) objects, rather than 
using [regular expressions](https://en.wikipedia.org/wiki/Regular_expression). 
As an example, let's write a handler that extracts a link, e-mail, 
and monospaced text from a message (one of each).

Here lies an important catch. **Telegram returns not the actual values, but their start position in the text and length**. 
Telegram measures `offset` and `length` in UTF-16 code units. Python indexes strings by Unicode code point. In `😀abc`, the letter `a` has Telegram offset 2 and Python index 1. Pass the full text to `entity.extract_from(message.text)`.

The example below demonstrates this best. 
In the screenshot, the first bot response is the result of naive parsing, 
while the second is the result of using the `extract_from()` method on the entity. 
The entire original text is passed to this method:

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
            # Incorrect
            # data[item.type] = message.text[item.offset : item.offset+item.length]
            # Correct
            data[item.type] = item.extract_from(message.text)
    await message.reply(
        "Here's what I found:\n"
        f"URL: {html.quote(data['url'])}\n"
        f"E-mail: {html.quote(data['email'])}\n"
        f"Code: {html.quote(data['code'])}"
    )
```

![Parsing entities](../images/en/messages/parse_entities.png)

## Link Previews {: id="link-previews" }

Usually, when sending a text message with links, 
Telegram tries to find and show a preview of the first link in the order. 
You can customize this behavior by passing a `LinkPreviewOptions` object to the `send_message()` method's `link_preview_options` argument:

```python
# New import
from aiogram.types import LinkPreviewOptions

@router.message(Command("links"))
async def cmd_links(message: Message):
    links_text = (
        "https://nplus1.ru/news/2024/05/23/voyager-1-science-data"
        "\n"
        "https://t.me/telegram"
    )
    # Link preview disabled
    options_1 = LinkPreviewOptions(is_disabled=True)
    await message.answer(
        f"No link previews\n{links_text}",
        link_preview_options=options_1
    )

    # -------------------- #

    # Small preview
    # To use prefer_small_media, you must also specify the URL
    options_2 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_small_media=True
    )
    await message.answer(
        f"Small preview\n{links_text}",
        link_preview_options=options_2
    )

    # -------------------- #

    # Large preview
    # To use prefer_large_media, you must also specify the URL
    options_3 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_large_media=True
    )
    await message.answer(
        f"Large preview\n{links_text}",
        link_preview_options=options_3
    )

    # -------------------- #

    # You can combine: small preview and positioning above the text
    options_4 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_small_media=True,
        show_above_text=True
    )
    await message.answer(
        f"Small preview above text\n{links_text}",
        link_preview_options=options_4
    )

    # -------------------- #

    # You can choose which link to use for the preview
    options_5 = LinkPreviewOptions(
        url="https://t.me/telegram"
    )
    await message.answer(
        f"Preview not for the first link\n{links_text}",
        link_preview_options=options_5
    )
```

Result:
![Link Preview Examples](../images/en/messages/link_preview_options.png)

Some preview parameters can also be specified by default in `DefaultBotProperties`, 
which was discussed at the beginning of the chapter.

## Bonus: Hiding a Link in Text {: id="bonus" }

There are situations when you want to send a long message with a picture, 
but the limit for captions on media files is only 1024 characters compared to 4096 for regular text messages. 
Adding a link to the media at the bottom looks unattractive. 
To solve this problem, the approach of "hidden links" in HTML markup was invented many years ago. 
The idea is that you can place a link in a [zero-width space](http://www.fileformat.info/info/unicode/char/200b/index.htm) 
and insert this structure at the beginning of the message. 
For the observer, there is nothing extra in the message, 
but the Telegram server sees everything and honestly adds the preview.

The aiogram developers even created a special helper method `hide_link()` for this:

```python
# new import!
from aiogram.types import LinkPreviewOptions
from aiogram.utils.markdown import hide_link

@router.message(Command("hidden_link"))
async def cmd_hidden_link(message: Message):
    await message.answer(
        f"{hide_link('https://telegra.ph/file/562a512448876923e28c3.png')}"
        f"Telegram Documentation: *exists*\n"
        f"Users: *do not read documentation*\n"
        f"Groosha:"
    )


@router.message(Command("hidden_link2"))
async def cmd_hidden_link2(message: Message):
    preview = LinkPreviewOptions(
        url="https://images.meme-arsenal.com/486c03d2bb9d2ef7588f8f16c282579a.jpg",
        prefer_large_media=True,
    )
    await message.answer("Another Bot API update!", link_preview_options=preview)
```

With `/hidden_link2`, the URL comes from `LinkPreviewOptions`. The message itself contains only the caption. For a longer illustrated article, use [Rich Messages](rich-messages.md).

![Image with Hidden Link](../images/en/messages/hidden_link.png)

And using LinkPreviewOptions (see above), 
you can place a media file on top with a long caption of 4096 characters below.

That's all for now. Until the next chapters!  
<s><small>Like, subscribe, and turn on notifications</small></s>
