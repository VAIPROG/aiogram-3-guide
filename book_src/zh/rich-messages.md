---
title: 富消息
description: 富消息
---

# 富消息

!!! info ""
    使用的 aiogram 版本: 3.31.0

多年来在 Telegram 中只有三种格式化消息的方式：**plaintext**，即不进行格式化，
**HTML** 和两种变体的 **Markdown**，其中一种已被标注为过时。当神经网络引发热潮时，消息内文本美化的能力开始显得相当匮乏。ChatGPT 能生成漂亮的表格、公式
和带脚注的列表，但在 Telegram 中无法不借助各种权宜之计就把这些全部展示出来。Bot API 的开发者在 Bot API 10.1（2026 年 6 月）的更新中添加了名为 Rich Messages 的功能，旨在解决这个问题。
在本章我们将讨论这些 Messages 到底有多“Rich”。

## 一般信息 {: id="intro" }

那么什么是“富媒体消息”（听起来有点尴尬，所以接下来我会用英语称它们为 Rich Messages 或 RM）？
文档是这样描述它们的：

"> Rich Messages 旨在用于高度结构化的响应：报告、来自 AI 的回答、 
> 文档、技术文章以及其他类似的复杂内容。
> 此类消息同时支持 Rich Markdown 和 Rich HTML。 
> Rich Markdown 使用 GitHub Flavored Markdown，并且可以在同一消息中直接包含受支持的 
> HTML 标签。Rich HTML 为机器人提供通过专用标签对更多格式化功能的更精确控制。"

> 支持的样式包括：  
> - 标题、段落、分隔线、列表和待办事项列表。  
> - 嵌套的行内格式化，包括粗体、斜体、下划线、删除线、剧透、代码、小写和大写。  
> - 带对齐、表题、边框、“条纹”样式、列合并和行合并的表格。  
> - 用于照片、视频和音频文件的媒体块，带有说明和署名。  
> - 块引用、重点引用、可折叠的 details 块、锚点和文档内链接。  
> - 脚注和可被引用的文本。  
> - 完全支持 LaTeX，包括行内公式和块级公式。  
> - 带坐标的地图、拼贴、幻灯片放映等更多内容。  

 > **Rich Messages 的限制**. 对 Rich Messages 适用以下限制：  
> - Rich Messages 的文本中最多 **32768** 个 UTF-8 字符，包括自定义表情的替代文本和公式的源代码。  
> - 最多 **500** 个块，包括嵌套块、列表项、编号列表项、表格行、引用块和块 `details`.  
> - 最多 **16** 级嵌套的格式和块。  
> - 总计最多 **50** 个媒体附件，包括照片、视频和音频文件。  
> - 表格中最多 **20** 列。

RM 看起来确实很棒。如果还没见过它们的实际效果，可以观看 
[文档](https://core.telegram.org/bots/features#advanced-formatting-options) 或在 
官方演示机器人 [@richtextdemobot](https://telegram.dog/richtextdemobot) 中查看。

## 与普通消息的区别 {: id="rich-vs-regular" }

Rich Messages **并不替代** 久经考验的 `sendMessage`，支持 MarkdownV2 和 HTML。
这是两种不同的工具，用于不同的场景：

* **普通消息** (`sendMessage`) — 这是一种适用于简短文本的轻量格式：输入确认、对话中的一句话，
  两行包含加粗词和链接的内容。同样保留一些“独占”功能，比如部分引用
  和将引用转发到其他聊天。

* **Rich Messages** (`sendRichMessage`) — 当你需要发送“复杂”文本时的好选择：报告、文档、
  来自神经网络的长回复。标题、表格、脚注、公式、可折叠块——所有以前不得不通过 PIL 将回复渲染成图片或搞出 ASCII 艺术来实现的内容。这样的消息在需要时也可以
  进行编辑——我们将在[下面](#editing)看看具体如何操作。

换句话说：如果你需要发送简单且简短的「完成 ✅」——这是 `sendMessage`. 
如果你需要发送带表格和脚注、占据半个屏幕的结构化报告——这是 `sendRichMessage`.

富消息没有 `parse_mode`。必须且只能在 `InputRichMessage` 的 `markdown`、`html` 和 [`blocks`](#blocks) 三个字段中填写一个。Bot API 10.2 新增的第三种方式允许直接用 Python 对象构建消息。

## 如何发送 Rich Message {: id="how-to-send" }

在 Bot API 中，用于发送的是方法 [sendRichMessage](https://core.telegram.org/bots/api#sendrichmessage)，
而内容本身由对象 [InputRichMessage](https://core.telegram.org/bots/api#inputrichmessage) 描述。

在两种不同的标记语言中准备文本的示例:

```python
from aiogram.types import InputRichMessage

# 使用 Markdown 的示例
md_content = InputRichMessage(markdown="# 标题\n\n你好，**世界**!")

# 使用 HTML 的示例 — 相同内容，不同语法
html_content = InputRichMessage(html="<h1>标题</h1><p>你好，<b>世界</b>!</p>")
```

接下来这个对象可以直接通过 `bot.send_rich_message(...)` 发送，或者通过位于 `Message` 的常用快捷方式：`answer_rich()` 和 `reply_rich()`

让我们构建一个有意义的示例，其中包含不同层级的标题、表格、公式和脚注。 这一次
通过 **Rich HTML** 来描述消息——为此只需将文本放入字段 `html`. 文本将作为
单独的常量来描述：

```python title="bot/handlers/rich_send.py"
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
```

这里发生了什么：

* 标题使用常见标签 `<h1>`…`<h6>`，段落使用标签 `<p>`. 
* 脚注是真正的交互式的，基于锚点实现双向跳转。 
在正文中，标记是 `<sup>`，其内部有锚点 `<a name="ref-1">`（返回点）和指向脚注文本的链接 `<a href="#note-1">1</a>`。在页脚（第5项）一切则相反。 
带有 name 属性的标签 `<a>` 定义锚点，而 `<a href="#name">` 是指向该锚点的消息内链接
(当 `<a href="#">` 为空时，链接会跳到开头). 
* 表格由标签 `<table>` 构成，包含行 `<tr>` 和单元格 `<td>`/`<th>`（表头单元格）。 
对齐由属性 `align` 指定（`left`/`center`/`right`），垂直对齐则由 `valign` 控制。 
还支持 `colspan`/`rowspan`、边框和“条纹”样式。 
* 块级公式是自定义标签 `<tg-math-block>`，内部为普通 LaTeX。Telegram 会自行渲染公式。 
* 页脚 `<footer>` —— 这里包含脚注文本以及返回标记的反向链接 ↩️：锚点 `<a name="note-1">` 
允许“跳转”到脚注下方，而链接 `<a href="#ref-1">` 返回到顶部。 
* 在 `<blockquote>` 内，可以看到行内标签（`<i>`, `<code>`, `<tg-spoiler>`) 在嵌套块中也能工作。 
* 快捷方式 `answer_rich()` 将 `InputRichMessage` 发送到相同的聊天。 
由于我们已填充字段 `html`，Telegram 将文本视为 Rich HTML.

结果如下： 

![富媒体消息](../images/zh/rich-messages/sendrich_dark.png#only-dark){ width="460" }
![富媒体消息](../images/zh/rich-messages/sendrich_light.png#only-light){ width="460" }

!!! warning "不要忘记转义"
    像在普通的 HTML 格式化中一样，任何不是标签一部分的符号 `<`, `>` 和 `&` 都需要替换为
    `&lt;`, `&gt;` 和 `&amp;`。否则 Telegram 会尝试把文本的一部分当作标签，从而破坏标记。

!!! tip "Markdown 和 HTML 可以混用"
    Rich Markdown 允许将受支持的 HTML 标签直接插入到 markdown 文本中。这在某些块用标签表达更简单而主要文本希望保留为 markdown 时很方便。如果需要对所有格式化功能进行完全控制——就像我们上面做的那样，直接使用 `html` 版本。
Telegram 会自动识别链接、电子邮箱、用户名、标签、命令、电话号码和银行卡号。如果希望示例中的 `/reset` 保持为普通文本，可以为这条消息关闭自动识别。

```python
InputRichMessage(markdown="/reset", skip_entity_detection=True)
```

## 用内容块构建消息 {: id="blocks" }

报告的结构随数据变化时，可以用 `InputRichMessage(blocks=...)`。每条消息只选用 `blocks`、`html` 或 `markdown` 之一。用数据行生成表格时，无需拼接 HTML 或转义内容。

### 内容块的结构 {: id="blocks-basics" }

各个类自动设置 `type`。标题必须指定 `size`，从 1（最大）到 6。`RichText` 可以是字符串、样式节点或二者组成的列表。列表项包含自己的 `blocks`。每个 `RichBlockTableCell` 都必须指定 `align` 和 `valign`。媒体说明使用 `RichBlockCaption(text=..., credit=...)`，Telegram 会忽略内层媒体对象的说明。

### 内容块速查 {: id="blocks-catalog" }

| 类 | 字段 |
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
| `InputRichBlockPhoto` / `Video` / `Animation` / `Audio` / `VoiceNote` | 媒体字段 + `caption` |
| `InputRichBlockDocument` | `document`, `caption` |
| `InputRichBlockCollage` / `InputRichBlockSlideshow` | `blocks`, `caption` |
| `InputRichBlockMap` | `location`, `zoom`, `width`, `height`, `caption` |
| `InputRichBlockThinking` | `text`, 仅用于[草稿](#streaming) |
地图的 `zoom` 取值为 0 至 24。宽和高各为 0 至 10000，两者之和不能超过 10000，长宽比最多为 20∶1。要给列表编号，请为每项设置 `value` 和编号类型 `type`（`a`、`A`、`i`、`I` 或 `1`）。可展开引文的内容放在 `text` 中，普通块引文则使用 `blocks`。

### 季度报告示例 {: id="blocks-example" }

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
```

## 消息内的按钮 {: id="buttons" }

从 Bot API 10.3 起，可以在段落中插入 `RichTextButton`，或用 `InputRichBlockButtons` 排列一行 1 至 8 个按钮。对应的 HTML 标签是 `<tg-button>` 和 `<tg-button-row>`。每个按钮只能指定一种操作。只有回调按钮能用 `style="link"`。标签只允许纯文本、自定义表情和日期时间。用 `DisabledButton()` 可以保留暂不可用的按钮。

点击回调按钮时，机器人会收到普通的 `CallbackQuery`。点击已禁用的按钮不会触发任何操作。普通的 `InlineKeyboardButton` 也支持 `disabled` 字段。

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
        InputRichBlockSectionHeading(text=f"版本{RELEASE}", size=1),
        InputRichBlockParagraph(text=[
            "测试通过，更新日志已写好。现在是周五 17:45。",
            "你可以",
            RichTextButton(button=RichMessageButton(
                text="复制版本号",
                copy_text=CopyTextButton(text=RELEASE),
            )),
            "，然后选择下方的操作。",
        ]),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="部署",
                    style="danger",
                    callback_data="release:deploy",
                ),
                RichMessageButton(
                    text="等到周一",
                    style="success",
                    callback_data="release:postpone",
                ),
            ],
            align="center",
        ),
        InputRichBlockButtons(
            buttons=[
                RichMessageButton(
                    text="更新日志",
                    style="primary",
                    url="https://github.com/aiogram/aiogram/releases",
                ),
                RichMessageButton(
                    text="帮助",
                    style="link",
                    callback_data="release:help",
                ),
                RichMessageButton(
                    text="回滚",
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
        "release:deploy": "已通知值班工程师。",
        "release:postpone": "周末愉快！",
        "release:help": "普通的 CallbackQuery 匹配了 F.data。",
    }
    await callback.answer(answers[callback.data], show_alert=True)
```

![富消息中的按钮](../images/zh/rich-messages/rich_buttons_dark.png#only-dark){ loading=lazy }
![富消息中的按钮](../images/zh/rich-messages/rich_buttons_light.png#only-light){ loading=lazy }

## 编辑 Rich Messages {: id="editing" }

我们学会了发送，现在来说说编辑。Bot API 并没有增加像 `editRichMessage` 这样的单独方法：
取而代之的是 [editMessageText](https://core.telegram.org/bots/api#editmessagetext) 增加了一个参数 `rich_message`。
参数 `text` 和 `rich_message` 互斥：必须只传递其中一个。
在 aiogram 中，相应地可以使用熟悉的快捷方式 `edit_text()`。

我们来做个小例子：在收到命令 `/sendrichedit` 时，机器人发送一个发布检查表（todo 列表——这是 RM 的一个“特色”）并带有一个内联按钮，点击该按钮后将把所有项标记为已完成：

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
# 发布检查表

进度: **0 / 3**

- [ ] 运行测试
- [ ] 更新文档
- [ ] 部署机器人
"""

CHECKLIST_AFTER = """\
# 发布检查表

进度: **3 / 3** 🎉

- [x] 运行测试
- [x] 更新文档
- [x] 部署机器人
"""


@router.message(Command("sendrichedit"))
async def cmd_send_rich_edit(
        message: Message,
) -> None:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="完成所有项目",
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

逐条说明：

1. 快捷方式 `answer_rich()` 接受 `reply_markup`，与普通的 `answer()` 完全相同：可以为 Rich Message 附加任意内联键盘。
2. 编辑 — 通过与普通消息相同的 `edit_text()`。由于我们没有传递 `reply_markup`，编辑后按钮会消失 — 所有事项已完成，已无可按。
3. 我们不是传递参数 `text`，而是传入包含新内容的 `rich_message` —— 普通的 `InputRichMessage`，与发送时完全相同。

![富消息](../images/zh/rich-messages/sendrichedit_dark.png#only-dark){ width="500" }
![富消息](../images/zh/rich-messages/sendrichedit_light.png#only-light){ width="500" }

### 用内容块更新清单 {: id="editing-blocks" }

在 `callback_data` 中传递下一步的序号。每次点击时同时重建清单和键盘。最后一步返回 `None`，移除键盘。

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
    "运行测试",
    "更新文档",
    "部署机器人",
]


def build_checklist(done: int) -> InputRichMessage:
    progress = ["进度：", RichTextBold(text=f"{done} /{len(TASKS)}")]
    if done >= len(TASKS):
        progress.append(" 🎉")

    return InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text="发布清单", size=1),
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
            text="完成下一项",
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

## 通过 `sendRichMessageDraft` 进行流式传输 {: id="streaming" }

我们来谈谈文本的流式传输。在之前的某次更新中为普通消息引入了 `sendMessageDraft`，Rich Messages 也存在类似的方法。实际上，关于流式传输已经在[另一篇单独说明](../blog/posts/project_threads_llm.md#streaming)中有相当详细的介绍，但有必要再重复一次基本原则。

流式传输的工作方式如下：

* 该方法向用户显示 **草稿** — 消息的临时预览。这个草稿是短暂的：它存在大约
  30 秒并会自行消失，不会保留在聊天记录中。
* 草稿有 `draft_id` — 非零标识符。所有带有相同 `draft_id` 的更新，Telegram 会将其动画化为
  同一个草稿的平滑变化，而不会闪烁。
* 当生成完成后，需要“固定”草稿：以普通的 `sendRichMessage` 发送已完成的消息。

```python title="bot/handlers/rich_stream.py"
import asyncio
from random import randint

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_stream")

# 我们将分块打印的最终文本。
FINAL_MARKDOWN = """\
# 什么是草稿的流式输出

方法 `sendRichMessageDraft` 在消息仍在生成时向用户显示**临时预览**
—— 就像逐步输出回复的神经网络助手一样。

## 工作原理

- 草稿是**短暂的**：它存在大约 30 秒并会自动消失。
- 所有具有相同 `draft_id` 的更新，Telegram 会将其动画化为平滑的编辑。
- 要让消息永久保留在聊天中，最后需要用普通的 `sendRichMessage` 发送它。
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
    # 生成随机草稿 ID
    draft_id = randint(1, 100_000_000)                            # [2]

    # 模拟在“第一个标记”到来之前的初始延迟：
    # 显示空文本的占位符并等待 2 秒。
    await bot.send_rich_message_draft(                            # [3]
        chat_id=message.chat.id,
        draft_id=draft_id,
        rich_message=InputRichMessage(
            markdown="<tg-thinking>思考中...</tg-thinking>"        # [4]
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

逐项说明：

1. 出于教学目的，我们将最终文本切成递增的前缀。在本机器人中，它们的位置会是来自 LLM 的令牌，
您会将这些令牌累积到缓冲区并定期以草稿形式发送。
2. `draft_id` 必须为非零。我们使用一个随机数作为这样的标识符。
3. 实际上这是发送下一段文本。请注意，该方法返回 `True`/`False`, \
而不是 `Message` 对象——这并非真正的消息，而是预览。
4. 占位符，可在完全没有文本时显示。顺便说一句，动画很漂亮。
5. 在更新之间稍作暂停，以免触及防刷限额。请根据你的负载调整间隔。
6. 收尾：用普通的 `answer_rich()` 发送完整文本。该消息将会保留在聊天中.

!!! note "不要尝试逐字符地流式传输"
    每次调用 `send_rich_message_draft` — 是一次网络请求。积累一个合理的缓冲区（几个词或一行）
    并每隔几百毫秒发送一次预览，否则 Telegram 很快就会对你施加限流。

在视频中动态演示如下：

![类型:视频](../images/rich-messages/streaming_dark.mp4)

### 停止生成 {: id="streaming-stop" }

把以下代码加到流式示例中，每次更新都传入 `can_stop=True`。启用 `keep_on_stop=True` 后，停止时草稿会短暂保留。按 `draft_id` 匹配事件，在 `finally` 中清理，再把最后一段内容作为正式消息发出。手动指定 `allowed_updates` 时，记得加入 `stopped_message_generation`。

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

## 媒体文件 {: id="media" }

公开图片可以直接在标记中使用 HTTPS 链接。本地文件和当前机器人已接收过的文件可以通过[媒体附件](#media-attach)发送。

在 Rich Markdown 中，对于媒体文件支持标准的 Markdown 语法: `![alt](URL "title")`. 然而
带有 alt 文本的部分（在普通网页上，当媒体文件未加载或处于“仅文本”模式时会使用）
在 Telegram 中不会显示，且可见的说明需要在 URL 之后用引号立即指定。
不过，看看下面的示例你就会明白：

```python title="bot/handlers/rich_media.py"
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

router = Router(name="rich_media")

GALLERY_MARKDOWN = """\
# HTTP 猫咪画廊

在一条富媒体消息中包含多张图片，每张都有说明和标题。

**204 No Content** — 服务器已成功处理请求，但响应体中没有要返回的内容。客户端保持在当前页面，并在需要时根据响应头刷新数据。

![](https://http.cat/images/204.jpg "HTTP 204 No Content")

**301 Moved Permanently** — 请求的资源已永久移动到 `Location` 头中给出的新地址。今后的所有请求和书签都应指向该地址，搜索引擎会随着时间更新链接。

![](https://http.cat/images/301.jpg "HTTP 301 Moved Permanently")

**418 I'm a teapot** — 这是来自愚人节 RFC 2324 的一个玩笑状态码：茶壶服务器坚决拒绝为咖啡冲泡。虽然在真实 API 中不使用，但作为一个受欢迎的彩蛋存在。

![](https://http.cat/images/418.jpg "HTTP 418 I am a Teapot")

在画廊下面可以继续写文本：标题、列表和其他内容照常工作。
"""


@router.message(Command("sendrichmedia"))
async def cmd_send_rich_media(
        message: Message,
) -> None:
    await message.answer_rich(
        rich_message=InputRichMessage(markdown=GALLERY_MARKDOWN),
    )
```

截图中成品消息的顶部:

![富消息](../images/rich-messages/sendrichmedia_dark.png#only-dark){ width="500" }
![富消息](../images/rich-messages/sendrichmedia_light.png#only-light){ width="500" }

!!! note "拼贴、幻灯片和其他媒体"
    几张图片连在一起——这是基本情况。要在 Rich HTML 中精细控制布局，有单独的
    标签： `<photo>`, `<video>` 和 `<audio>` 用于单个媒体，还有自定义的 `<tg-collage>`（拼贴）和
    `<tg-slideshow>`（幻灯片），媒体块被嵌入其中。可以在
    [@richtextdemobot](https://telegram.dog/richtextdemobot) 现场体验渲染。


### 本地文件和 `file_id` {: id="media-attach" }

从 Bot API 10.2 起，`tg://photo`、`tg://video` 或 `tg://audio` 链接中的标识符必须与 `media` 中的条目一致。可用 1 至 64 个英文字母、数字、连字符或下划线。复用文件时，把 `FSInputFile(...)` 换成同一个机器人取得的 `file_id`。

各语言的示例共用 `code/02_rich_messages/bot/assets` 目录中的文件。在 `rich_media.py` 中按模块所在位置计算路径，这样更换工作目录后也能找到文件。如果把示例复制到其他项目，请将 `ASSETS` 指向自己的目录。保留已有的路由。

```python title="code/zh/02_rich_messages/rich_media.py"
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
        markdown='![](tg://photo?id=logo "标志")',
        media=[InputRichMessageMedia(
            id="logo", media=InputMediaPhoto(media=FSInputFile(ASSETS / "logo.png")),
        )],
    ))
```

`file_id` 只能由获得它的机器人使用。先给机器人发一张照片，再回复这张照片并发送 `/sendrichmediafileid`。处理函数选取最大尺寸的照片。标记中的链接与[上传示例](#media-attach)相同。

```python
@router.message(Command("sendrichmediafileid"))
async def reuse_photo(message: Message):
    source = message.reply_to_message
    if source is None or not source.photo:
        await message.answer("请回复照片并发送 /sendrichmediafileid。")
        return
    photo = InputMediaPhoto(media=source.photo[-1].file_id)
    await message.answer_rich(rich_message=InputRichMessage(
        markdown="![](tg://photo?id=logo)",
        media=[InputRichMessageMedia(id="logo", media=photo)],
    ))
```

链接 `tg://photo?id=logo` 指定图片在消息中的位置，`media` 中对应的条目决定从哪里读取文件。同一份模板既能使用本地文件，也能使用公开网址或 Telegram 的 `file_id`。不同机器人可以通过 `file_unique_id` 识别同一个文件，但不能用这个标识符发送文件。详见[上传文件](messages-media.md#uploading-media)。

### 文档 {: id="media-document" }

对于公开文档，直接在 Markdown 中写 `![](https://telegram.org/example/document.zip "版本说明")` 即可。发送本地 PDF 时，在模板中写入 `tg://document?id=notes`，并在附件中设置 `id="notes"`。使用 HTML 时，将 `<tg-document>` 和说明文字一起放在 `<figure>` 中。

```python
@router.message(Command("sendrichdoc"))
async def send_notes(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://document?id=notes "4.2.0 版本说明")',
        media=[InputRichMessageMedia(
            id="notes",
            media=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        )],
    ))
```

```html
<figure>
  <tg-document src="https://telegram.org/example/document.zip"></tg-document>
  <figcaption>4.2.0 版本说明</figcaption>
</figure>
```

使用内容块时，说明文字要放在 `InputRichBlockDocument` 上。Telegram 会忽略内部 `InputMediaDocument` 的说明文字。将文档块直接放进 `blocks` 列表即可，无需匹配标识符。

```python
@router.message(Command("sendrichdocblocks"))
async def send_notes_blocks(message: Message):
    document = InputRichBlockDocument(
        document=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        caption=RichBlockCaption(text="4.2.0 版本说明"),
    )
    await message.answer_rich(rich_message=InputRichMessage(blocks=[document]))
```

依次发送 `/sendrichdoc` 和 `/sendrichdocblocks`。两条回复应包含同一个 PDF 和相同的说明文字。如果只能看到文件，请检查 `caption` 设置在哪一层。

## 如何捕获并解析 富消息 {: id="parsing" }

除了发送富消息之外，还需要学会接收并“理解”它们。况且，率先掌握这种新消息类型的，正是垃圾邮件发送者。类 [Message](https://core.telegram.org/bots/api#message)
新增了一个名为 `rich_message`、类型为 [RichMessage](https://core.telegram.org/bots/api#richmessage) 的新字段。它会在机器人收到 RM 时被填充。

`RichMessage` 的结构很简单：它是一个区块的列表（`blocks`）。每个区块都有一个通用字段 `type`（`heading`, `paragraph`,
`table`, `list`, `photo`, `slideshow`, `collage`, `footer` 等等），文本区块在字段 `text` 中包含由
`RichText` 组成的树。该树可以是字符串、节点列表或带样式的节点（粗体、斜体……），其内部又包含
`RichText`。要从中提取“纯”文本，写一个小的递归函数会很方便：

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
    # 自定义表情没有嵌套的 text，但有替代文本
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
        f"Rich Message 由 {len(blocks)} 个块组成。",
        f"组成：{stats}",
    ]
    if headings:
        toc = "\n".join(f"• {title}" for title in headings)
        lines.append(f"\n标题：\n{toc}")
    if table is not None:
        first_row = " | ".join(flatten_text(cell.text) for cell in table.cells[0])
        lines.append(f"\n表格的第一行：{first_row}")

    await message.answer("\n".join(lines))
```

我们来分解关键点：

1. 递归的基本情况：如果节点 — 普通字符串，就原样返回它。
2. 如果节点 — 列表，将每个元素遍历的结果拼接起来。
3. 自定义表情没有嵌套的 `text`，但有 `alternative_text` — 使用它。
4. 在其他所有情况下这是一个带样式的节点：进入它的字段 `text` 再深入一层。
5. 魔法过滤器 `F.rich_message` 只有在传入消息的字段 `rich_message` 被填充时才会触发。
   这样我们就能捕获富消息，并且不干扰命令。
6. 按出现顺序收集块。
7. 将所有标题收集到目录中。顺便可以看到 `flatten_text` 如何从标题中提取文本，
   即使它被斜体或加粗包裹。
8. 如果内部有表格，则取出它的第一行。单元格位于 `table.cells` 中，作为列表的列表（`行 → 单元格`），
   而单元格的文本又是一个 RichText 树。

如果把机器人转发它自己的带 HTTP 猫的示例，你应该会看到以下消息：

```
Rich Message 由 9 个块。
组成：
• heading
• paragraph
• paragraph
• photo
• paragraph
• photo
• paragraph
• photo
• paragraph

标题：
• HTTP 猫咪画廊
```


## 结论 {: id="conclusion" }

Rich Messages — 这是 Telegram 对神经网络时代和 Markdown 广泛使用的早该有的回应。
在本章中，我们学会了发送此类消息（通过 `markdown`/`html`）、编辑它们、按块解析传入消息并通过临时草稿流式传输回复。镜头之外还有许多块——地图、可折叠的 `details`,
音频和视频、块状公式——但原理到处都是相同的，所以掌握了基础后，其余内容你可以通过 [文档](https://core.telegram.org/bots/api#inputrichmessage) 和 [演示机器人](https://telegram.dog/richtextdemobot) 学会。