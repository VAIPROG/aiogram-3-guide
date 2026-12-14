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

![日期与时间](../images/messages_text/date_and_time_dark.png#only-dark){ loading=lazy }
![日期与时间](../images/messages_text/date_and_time_light.png#only-light){ loading=lazy }

同一函数上的多个装饰器表示“或”。匹配英文时可用 `F.text.casefold() == "date"` 忽略大小写。同一装饰器内用逗号分隔的过滤条件表示“且”，因此 `@router.message(F.text, F.chat.id == 123456)` 只接收该聊天中的文本。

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

用 `answer()` 向当前聊天发送消息，`reply()` 还会引用收到的消息。使用 `bot.send_message()` 时需要明确指定目标聊天。

```python
@router.message(Command("answer_and_reply"))
async def send(message: Message):
    await message.answer("1")
    await message.reply("2")
    await message.bot.send_message(chat_id=message.chat.id, text="3")
```

![发送和回复](../images/messages_text/answer_and_reply_dark.png#only-dark){ loading=lazy }
![发送和回复](../images/messages_text/answer_and_reply_light.png#only-light){ loading=lazy }

## 格式化输出 {: id="formatting-options" }

发送消息时选择格式由 `parse_mode` 参数决定，例如：
```python
from aiogram import F
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
from aiogram.enums import ParseMode

# 如果不指定过滤器 F.text，
# 那么处理程序甚至会对带有标题 /formatting 的图片起作用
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

![各种格式的 Hello world](../images/ru/messages/l02_1.png)

如果机器人中普遍使用某种格式，那么每次都指定 `parse_mode` 参数会很麻烦。幸运的是，
在 aiogram 中，您可以设置机器人的默认参数。为此，创建 `DefaultBotProperties` 对象
并将所需设置传递给它：

```python
from aiogram.client.default import DefaultBotProperties

bot = Bot(
    token="123:abcxyz",
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
        # 这里还有许多其他有趣的设置
    )
)

# 在函数中的某个地方...
await message.answer("带有 <u>HTML 标记</u> 的消息")
# 要在特定请求中明确禁用格式，
# 传递 parse_mode=None
await message.answer(
    "没有 <s>任何标记</s> 的消息", 
    parse_mode=None
)
```

![设置默认标记类型](../images/ru/messages/l02_2.png)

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
# 新导入！
from datetime import datetime

@router.message(F.text)
async def echo_with_time(message: Message):
    # 获取当前时间（本地时区）
    time_now = datetime.now().strftime('%H:%M')
    # 创建带下划线的文本
    added_text = html.underline(f"Created at {time_now}")
    # 发送带有添加文本的新消息
    await message.answer(f"{message.text}\n\n{added_text}", parse_mode="HTML")
```

![添加的文本（失败的尝试）](../images/ru/messages/keep_formatting_bad.png)

嗯，出了问题，为什么原始消息的格式坏了？
这是因为 `message.text` 返回纯文本，没有任何格式。要获得所需格式的文本，
我们将使用替代属性：`message.html_text` 或 `message.md_text`。现在我们需要第一个。
在上面的示例中将 `message.text` 替换为 `message.html_text`，我们得到正确的结果：

![添加的文本（成功）](../images/ru/messages/keep_formatting_good.png)

## 处理 entities {: id="message-entities" }

Telegram 大大简化了开发人员的生活，在其一方对用户消息进行预处理。例如，
某些实体，如电子邮件、电话号码、用户名等，可以不用 [正则表达式](https://zh.wikipedia.org/wiki/正则表达式)
提取，而可以直接从对象 [Message](https://core.telegram.org/bots/api#message) 和
`entities` 字段中提取，该字段包含 [MessageEntity](https://core.telegram.org/bots/api#messageentity)
类型对象的数组。作为例子，让我们编写一个处理程序，从消息中提取链接、电子邮件和等宽文本（每个一个）。
这里隐藏着一个重要的陷阱。**Telegram 返回的不是值本身，而是它们在文本中的开始和长度**。
Telegram 的 `offset` 和 `length` 以 UTF-16 代码单元为单位，Python 则按 Unicode 码点索引字符串。在 `😀abc` 中，字母 `a` 在 Telegram 中的偏移量为 2，在 Python 中的索引为 1。请把完整文本传给 `entity.extract_from(message.text)`。

下面的例子最好地演示了这一点。在屏幕截图中，机器人的第一条回复是"粗暴"解析的结果，
第二条是应用 aiogram 方法 `extract_from()` 到实体的结果。为其传递整个原始文本：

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
        f"密码：{html.quote(data['code'])}"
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
