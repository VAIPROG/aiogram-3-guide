---
title: 文本消息
---

# 文本消息

示例使用 aiogram 3.30.0.

大多数对话从 `/start` 开始。本章介绍机器人如何选择处理函数、回复消息并保留格式。我们会用到 HTML 和 MarkdownV2。旧版 Markdown 已经弃用，[富消息](rich-messages.md)另有专章介绍。

## 接收文本 {: id="text" }

单独使用 `@router.message()` 也会匹配照片和贴纸。加上 `F.text` 就只接收文本。与字符串比较时必须全文匹配。找到第一个匹配项后就会停止查找，所以先注册条件更具体的处理函数。

```python
from datetime import datetime
from aiogram import F, Router
from aiogram.types import Message

router = Router()

@router.message(F.text == "日期")
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))

@router.message(F.text == "时间")
async def current_time(message: Message):
    await message.answer(datetime.now().strftime("%H:%M"))
```

![日期与时间](../images/zh/messages/date_and_time_dark.png#only-dark){ loading=lazy }
![日期与时间](../images/zh/messages/date_and_time_light.png#only-light){ loading=lazy }

机器人使用运行它的服务器的时钟和时区。如果希望用户输入“日期”或英文 `date` 都能收到回复，可以用下面的处理器替换原来的日期处理器。同一个函数上的两个装饰器表示“或”，满足任意一个条件即可。

```python
@router.message(F.text == "日期")
@router.message(F.text == "date")
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))
```

如果还想接受 `Date`、`DATE` 等写法，可以把第二个条件换成 `F.text.casefold() == "date"`。下面展示只匹配英文的正则表达式写法。`(?i)` 表示忽略大小写，首尾的锚点可以防止 `update` 这样的单词也被匹配。

```python
@router.message(F.text.regexp(r"(?i)^date$"))
async def current_date(message: Message):
    await message.answer(datetime.now().strftime("%d.%m.%Y"))
```

同一个装饰器中用逗号分隔的条件必须同时成立。这个处理器只接收来自聊天 `123456` 的文本。请换成自己的聊天 ID，并把它注册在条件更具体的处理器之后。

```python
@router.message(F.text, F.chat.id == 123456)
async def text_from_one_chat(message: Message):
    await message.answer(message.text, parse_mode=None)
```

## 命令 {: id="commands" }

Telegram 命令以斜杠开头，后面最多有 32 个拉丁字母、数字或下划线。在群组中，`Command` 过滤器能识别 `/start@your_bot`，并跳过发给其他机器人的命令。

```python
from aiogram.filters import Command, CommandObject, CommandStart

@router.message(CommandStart(deep_link=False))
async def start(message: Message):
    await message.answer("你好！")
```

??? warning "第一条消息可能是其他命令"
    在机器人的简介里添加 `/help`，先点击这条命令，再点击“开始”。机器人最先收到的是 `/help`。如果只在处理 `/start` 时创建用户记录，处理 `/help` 时就查不到这条记录。请在需要用户记录的地方检查它是否存在。

## 命令及其参数 {: id="commands-args" }

Telegram [为用户提供](https://core.telegram.org/bots/features#inputs) 许多输入信息的方式。
其中之一是命令：以斜杠开头的关键字，例如 `/new` 或 `/ban`。有时，机器人可能被设计为
在命令本身之后期望一些 _参数_，例如 `/ban 2d` 或 `/set_timer 20h This is delayed message`。
aiogram 包含一个 `Command()` 过滤器，可以简化开发人员的生活。实现最后一个例子：

```python
@router.message(Command("set_timer"))
async def cmd_set_timer(
        message: Message,
        command: CommandObject
):
    # 如果没有传递任何参数，
    # 那么 command.args 将为 None
    if command.args is None:
        await message.answer(
            "Error: no arguments passed"
        )
        return
    # 尝试按第一个空格将参数分成两部分
    try:
        delay_time, text_to_send = command.args.split(" ", maxsplit=1)
    # 如果我们得到少于两个部分，将抛出 ValueError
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

尝试使用不同的参数传递命令（或根本不使用参数）并检查响应：

![命令参数](../images/ru/messages/command_args.png)

在组中可能会出现命令的小问题：Telegram 自动突出显示以斜杠开头的命令，这有时会导致这样的情况
（感谢我亲爱的订户帮助创建屏幕截图）：

![命令洪泛](../images/ru/messages/commands_flood.png)

## 自定义前缀 {: id="prefixes" }

为了避免这种情况，您可以强制机器人对具有其他前缀的命令做出反应。它们不会被突出显示，
并且需要完全手动输入，所以自己评估这种方法的好处。

```python
@router.message(Command("custom1", prefix="%"))
async def cmd_custom1(message: Message):
    await message.answer("看到命令了！")


# 同一条命令可以使用 / 或 ! 作为前缀。
@router.message(Command("custom2", prefix="/!"))
async def cmd_custom2(message: Message):
    await message.answer("也看到这个了！")
```

![机器人回复 %custom1 和 !custom2](../images/zh/messages/custom_prefixes_dark.png#only-dark){ loading=lazy }
![机器人回复 %custom1 和 !custom2](../images/zh/messages/custom_prefixes_light.png#only-light){ loading=lazy }

在组中使用自定义前缀的问题只在于，启用了隐私模式的非管理员机器人（默认情况下）
可能由于 [特性](https://core.telegram.org/bots/faq#what-messages-will-my-bot-get)
看不到这样的命令。最常见的用例是已经是管理员的群组审核机器人。

## 深层链接 {: id="deeplinks" }

### 处理链接 {: id="handling" }

打开 `https://t.me/your_bot?start=help` 并点击“开始”，机器人就会收到 `/start help`。请在通用的启动处理函数之前注册以下函数。两种入口都会显示同一份帮助。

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

### 生成链接 {: id="generating" }

启动参数最多含 64 个字符，可用 `A-Z`、`a-z`、`0-9`、`_` 和 `-`。如需其他字符，请设置 `encode=True` 并使用 `CommandStart(deep_link=True, deep_link_encoded=True)` 解码。结果在 `command.args` 中。

```python
from aiogram.utils.deep_linking import create_start_link

async def file_link(bot):
    return await create_start_link(bot, "secretfile_42")
```

启动参数不能直接包含“第 2 章”中的汉字和空格。设置 `encode=True` 后，[aiogram](https://docs.aiogram.dev/en/latest/utils/deep_linking.html) 会用 URL 安全的 Base64 编码文本。编码后的参数不能超过 64 个字符。可以单独测试下面的处理器，也可以把它注册在处理 `help` 等明文参数的处理器之后。

```python
from aiogram import html
from aiogram.filters import CommandObject, CommandStart
from aiogram.utils.deep_linking import create_start_link

async def chapter_link(bot):
    return await create_start_link(bot, "第 2 章", encode=True)

@router.message(CommandStart(deep_link=True, deep_link_encoded=True))
async def start_encoded_deeplink(message: Message, command: CommandObject):
    await message.answer(html.quote(command.args), parse_mode="HTML")
```

### 群组和小程序 {: id="groups" }

用 `create_startgroup_link()` 生成带 `startgroup` 的链接，选择群组后会发送 `/start@your_bot payload`。`create_startapp_link()` 通过 `startapp` 将参数传给小程序。任何人都能手动输入参数，所以发送文件前要检查权限。处理邀请时，还要确认被邀请人是新用户且没有邀请自己。

[Telegram 客户端链接文档](https://core.telegram.org/api/links)还介绍了如何通过链接打开聊天、帖子和其他页面。

## 发送文本 {: id="sending" }

Telegram 的 [sendMessage](https://core.telegram.org/bots/api#sendmessage) 方法需要聊天 ID 和消息文本。发送 `/answer_and_reply` 后，三条消息都会出现在当前聊天中，只有第二条会引用你发送的命令。`answer()` 和 `reply()` 会从收到的消息中获取聊天 ID。使用 `bot.send_message()` 时需要自己指定 `chat_id`，因此也可以向机器人有发言权限的其他聊天发送消息。

```python
@router.message(Command("answer_and_reply"))
async def send(message: Message):
    await message.answer("1")
    await message.reply("2")
    await message.bot.send_message(chat_id=message.chat.id, text="3")
```

如果想让机器人回复自己刚刚发出的消息，可以保存 `answer()` 返回的 `Message` 对象，再调用 `first.reply()`。试着发送 `/reply_demo`，然后点击第二条消息中的引用，Telegram 就会跳转到第一条消息。

```python
@router.message(Command("reply_demo"))
async def reply_demo(message: Message):
    first = await message.answer("这是一条新消息。")
    await first.reply("这条消息回复了第一条消息。")
    await message.bot.send_message(chat_id=message.chat.id, text="这里明确指定了聊天 ID。")
```

![第二条消息引用了机器人发出的第一条消息](../images/zh/messages/reply_demo_dark.png#only-dark){ loading=lazy }
![第二条消息引用了机器人发出的第一条消息](../images/zh/messages/reply_demo_light.png#only-light){ loading=lazy }

## 格式化输出 {: id="formatting-options" }

参数 `parse_mode` 告诉 Telegram 如何解析标记。创建机器人时，先把 HTML 设为默认模式。这里的 `config` 来自[快速入门](quickstart.md)。加上 `F.text` 后，只有文本消息中的 `/formatting` 才能触发处理器。如果省略这个过滤器，在照片说明中写入同一命令也可能触发处理器。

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
    await message.answer("你好，<b>世界</b>!", parse_mode=ParseMode.HTML)
    await message.answer(r"你好，*世界*\!", parse_mode=ParseMode.MARKDOWN_V2)
    await message.answer("带有 <u>HTML 标记</u> 的消息")
    await message.answer("没有 <s>任何标记</s> 的消息", parse_mode=None)
```

![两条带粗体的问候语、带下划线的文本和原样显示的标签](../images/zh/messages/formatting_dark.png#only-dark){ loading=lazy }
![两条带粗体的问候语、带下划线的文本和原样显示的标签](../images/zh/messages/formatting_light.png#only-light){ loading=lazy }

前两条问候语的显示效果相同。HTML 用 `<b>` 表示粗体，MarkdownV2 用星号，还需要在英文感叹号 `!` 前加反斜杠。字符串前缀 `r` 会保留这个反斜杠。第三次调用使用默认的 HTML 模式，部分文字带有下划线。最后一次调用传入 `parse_mode=None`，关闭本次解析，因此能直接看到 `<s>` 标签。

## 输入转义 {: id="input-escaping" }

通常会出现这样的情况：最终消息文本事先不知道，并根据某些外部数据形成：用户名、
其输入等。编写一个对 `/hello` 命令的处理程序，它将按用户的全名（`first_name + last_name`）
问候用户，例如："Hello, Ivan Ivanov"：

```python
from aiogram.filters import Command, CommandObject

@router.message(Command("hello"))
async def cmd_hello(message: Message):
    await message.answer(
        f"Hello, <b>{message.from_user.full_name}</b>",
        parse_mode=ParseMode.HTML
    )
```

一切似乎都很好，机器人向用户问好：

![/hello 命令的工作](../images/ru/messages/cmd_hello_before.png)

但是一个名字为 &lt;Slavik777&gt; 的用户到来了，机器人沉默了！而且在日志中看到以下内容：
`aiogram.exceptions.TelegramBadRequest: Telegram server says - Bad Request: can't parse entities: 
Unsupported start tag "Slavik777" at byte offset 7`

哎呀，我们有 HTML 格式模式，Telegram 试图将 &lt;Slavik777&gt; 解析为 HTML 标签。不好。
但这个问题有几个解决方案。首先：转义传递的值。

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

第二个稍微复杂一些，但更高级：使用一个特殊的工具，它将分别收集文本和有关
应该格式化哪些部分的信息。

```python
from aiogram.filters import Command, CommandObject
from aiogram.utils.formatting import Text, Bold

@router.message(Command("hello2"))
async def cmd_hello2(message: Message):
    content = Text(
        "你好，",
        Bold(message.from_user.full_name)
    )
    await message.answer(
        **content.as_kwargs()
    )
```

在上面的例子中，构造 `**content.as_kwargs()` 将返回参数 `text`、`entities`、`parse_mode`
并将它们代入 `answer()` 调用。

![修复后 /hello 命令的工作](../images/ru/messages/cmd_hello_after.png)

提到的格式化工具相当复杂，
[官方文档](https://docs.aiogram.dev/en/latest/utils/formatting.html) 演示了方便的复杂构造显示，例如：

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

![高级示例](../images/ru/messages/advanced_example.png)

!!! info ""
    有关各种格式化方法和支持的标签的更多信息可在
    [Bot API 文档](https://core.telegram.org/bots/api#formatting-options)中找到。

## 保留格式 {: id="keep-formatting" }

假设机器人应该从用户那里获取格式化的文本并向其中添加一些内容，例如时间戳。
让我们编写一些简单的代码：

```python
from datetime import datetime
from aiogram import html

@router.message(F.text)
async def echo_with_time(message: Message):
    time_now = datetime.now().strftime('%H:%M')
    added_text = html.underline(f"创建于 {time_now}")
    await message.answer(f"{message.text}\n\n{added_text}", parse_mode="HTML")
```

![添加的文本（失败的尝试）](../images/ru/messages/keep_formatting_bad.png)

第一条回复丢失了原有格式，因为 `message.text` 只包含纯文本。直接把用户输入的 `<b>` 或 `&` 插入 HTML 还可能改变显示效果或引发解析错误。请用下面的版本替换原来的处理器。`message.html_text` 会还原格式并转义用户输入的特殊字符。使用 MarkdownV2 时，请改用 `message.md_text`，选择相应的解析模式，并用 MarkdownV2 设置时间戳的格式。

```python
@router.message(F.text)
async def echo_with_time(message: Message):
    time_now = datetime.now().strftime('%H:%M')
    added_text = html.underline(f"创建于 {time_now}")
    await message.answer(f"{message.html_text}\n\n{added_text}", parse_mode="HTML")
```

![添加的文本（成功）](../images/ru/messages/keep_formatting_good.png)

## 处理 entities {: id="message-entities" }

Telegram 用 [MessageEntity](https://core.telegram.org/bots/api#messageentity) 标记[消息](https://core.telegram.org/bots/api#message)中的文本片段。对于直接显示的网址、电子邮件地址和行内代码，实体会标明起始位置和长度。对于带有显示文字的链接（`text_link`），目标地址保存在 `item.url` 中，从正文中提取到的是链接的显示文字。

!!! info "为什么文档中还提到了 UTF-8？"
    Bot API 使用 UTF-8 编码传输 JSON。处理器收到的文本已经解码为 Python 字符串。Python 按 Unicode 码点索引字符串，Telegram 则用 UTF-16 代码单元计算 `offset` 和 `length`。下面两个表情符号各占两个 UTF-16 代码单元，空格再占一个。因此网址在 Telegram 中的偏移量是 5，在 Python 中的索引是 3。

```python
from aiogram.types import MessageEntity

text = "😀🚀 https://example.org"
url = MessageEntity(type="url", offset=5, length=19)
assert text.index("https") == 3
assert text[url.offset:url.offset + url.length] == "tps://example.org"
assert url.extract_from(text) == "https://example.org"
```

调用 `extract_from()` 时传入完整字符串。下面的处理器会保留每种类型最后一次出现的内容，缺失的项显示为 `<N/A>`。提取媒体说明中的实体时，请配合使用 `message.caption_entities` 和 `message.caption`。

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
            # 不正确
            # data[item.type] = message.text[item.offset : item.offset+item.length]
            # 正确
            data[item.type] = item.extract_from(message.text)
    await message.reply(
        "我找到了以下内容：\n"
        f"URL: {html.quote(data['url'])}\n"
        f"E-mail: {html.quote(data['email'])}\n"
        f"代码：{html.quote(data['code'])}",
        parse_mode="HTML",
    )
```

![解析 entities](../images/ru/messages/parse_entities.png)

## 链接预览 {: id="link-previews" }

通常，在发送带有链接的文本消息时，Telegram 会尝试查找并显示序列中第一个链接的预览。
可以通过将 `link_preview_options` 作为 `send_message()` 方法的参数传递 `LinkPreviewOptions` 对象
来自定义此行为：

```python
# 新导入
from aiogram.types import LinkPreviewOptions

@router.message(Command("links"))
async def cmd_links(message: Message):
    links_text = (
        "https://nplus1.ru/news/2024/05/23/voyager-1-science-data"
        "\n"
        "https://t.me/telegram"
    )
    # 禁用链接
    options_1 = LinkPreviewOptions(is_disabled=True)
    await message.answer(
        f"No link preview\n{links_text}",
        link_preview_options=options_1
    )

    # -------------------- #

    # 小预览
    # 要使用 prefer_small_media，必须还指定 url
    options_2 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_small_media=True
    )
    await message.answer(
        f"Small preview\n{links_text}",
        link_preview_options=options_2
    )

    # -------------------- #

    # 大预览
    # 要使用 prefer_large_media，必须还指定 url
    options_3 = LinkPreviewOptions(
        url="https://nplus1.ru/news/2024/05/23/voyager-1-science-data",
        prefer_large_media=True
    )
    await message.answer(
        f"Large preview\n{links_text}",
        link_preview_options=options_3
    )

    # -------------------- #

    # 您可以组合：小预览和在文本上方放置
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

    # 您可以选择哪个链接将用于预览
    options_5 = LinkPreviewOptions(
        url="https://t.me/telegram"
    )
    await message.answer(
        f"Preview not of the first link\n{links_text}",
        link_preview_options=options_5
    )
```

结果：
![链接预览示例](../images/ru/messages/link_preview_options.png)

还可以在 `DefaultBotProperties` 中指定某些预览参数，如本章开头所述。

## 奖励：在文本中隐藏链接 {: id="bonus" }

有时您想发送一条长消息和一张图片，但媒体文件的标题限制只有 1024 个字符，
而普通文本的限制是 4096，将链接放在底部看起来不太好。
为了解决这个问题，许多年前人们想出了"隐藏链接"的 HTML 标记方法。
要点是您可以将链接放在 [零宽度空间](http://www.fileformat.info/info/unicode/char/200b/index.htm)
中，并将整个构造插入到消息的开头。对于观察者来说，消息中没有多余的东西，
但 Telegram 服务器看到一切，并诚实地添加了预览。
aiogram 开发人员为此做了一个特殊的帮助方法 `hide_link()`：
```python
# 新导入！
from aiogram.types import LinkPreviewOptions
from aiogram.utils.markdown import hide_link

@router.message(Command("hidden_link"))
async def cmd_hidden_link(message: Message):
    await message.answer(
        f"{hide_link('https://telegra.ph/file/562a512448876923e28c3.png')}"
        f"Telegram Documentation: *exists*\n"
        f"Users: *don't read documentation*\n"
        f"Pear:"
    )


@router.message(Command("hidden_link2"))
async def cmd_hidden_link2(message: Message):
    preview = LinkPreviewOptions(
        url="https://images.meme-arsenal.com/486c03d2bb9d2ef7588f8f16c282579a.jpg",
        prefer_large_media=True,
    )
    await message.answer("Bot API 又更新了！", link_preview_options=preview)
```

在 `/hidden_link2` 示例中，网址由 `LinkPreviewOptions` 指定，消息正文只包含说明文字。要发送带插图的长文，可以使用[富消息](rich-messages.md)。

![带有隐藏链接的图像](../images/ru/messages/hidden_link.png)

使用 LinkPreviewOptions（见上文），您可以在顶部放置一个媒体文件，
在下方放置一个长 4096 个字符的标题。

就这样。直到下一章！
<s><small>点赞、订阅、按铃</small></s>
