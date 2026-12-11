---
title: 媒体文件
---

# 媒体文件

示例使用 aiogram 3.30.0.

本章介绍如何上传和下载文件、将照片组成相册，以及如何处理服务消息。

## 发送文件 {: id="uploading-media" }

除了普通文本消息外，Telegram 还允许交换各种类型的媒体文件：照片、视频、动画、
地理位置、贴纸等。大多数媒体文件都有 `file_id` 和 `file_unique_id` 属性。
第一个可用于多次重新发送同一文件，而且发送会是即时的，因为文件已经位于 Telegram 服务器上。
这是最首选的方法。

例如，以下代码将强制机器人立即用用户发送的同一 gif 回复用户：

```python
@dp.message(F.animation)
async def echo_gif(message: Message):
    await message.reply_animation(message.animation.file_id)
```

!!! warning "始终使用正确的 file_id!"
    机器人应该仅使用它直接接收的 `file_id`，例如，
    从用户在私聊中或在组/频道中"看到"媒体文件。同时，
    如果您尝试使用来自另一个机器人的 `file_id`，这 _可能会起作用_，
    但在某个时间点您将收到错误 **wrong url/file_id specified**。
    所以——只有自己的 `file_id`！

与 `file_id` 不同，标识符 `file_unique_id` 不能用于重新发送或下载媒体文件，
但对于特定媒体的所有机器人都是相同的。当多个机器人需要知道它们自己的 `file_id`
指代同一个文件时，通常需要 `file_unique_id`。

如果文件在 Telegram 服务器上不存在，机器人可以通过三种不同的方式上传：
作为文件系统中的文件、通过链接和直接作为字节集。为了加快发送速度并更好地对待
信使的服务器，应该一次性上传（upload）文件，之后使用 `file_id`，
该 ID 在首次上传媒体后将可用。

在 aiogram 3.x 中有 3 个类用于发送文件和媒体 - `FSInputFile`、`BufferedInputFile`、
`URLInputFile`，您可以在 [文档](https://docs.aiogram.dev/en/dev-3.x/api/upload_file.html)中了解它们。

让我们考虑使用所有不同方式发送图像的简单示例：
```python
from aiogram.types import FSInputFile, URLInputFile, BufferedInputFile

@dp.message(Command('images'))
async def upload_photo(message: Message):
    # 我们将存储发送的文件的 file_id，以便之后使用它们
    file_ids = []

    # 要演示 BufferedInputFile，我们将使用"经典"
    # 通过 `open()` 打开文件。但一般来说，这种方法
    # 最适合从内存中发送字节
    # 在进行某些操作之后，例如，通过 Pillow 编辑
    with open("buffer_emulation.jpg", "rb") as image_from_buffer:
        result = await message.answer_photo(
            BufferedInputFile(
                image_from_buffer.read(),
                filename="image from buffer.jpg"
            ),
            caption="Image from buffer"
        )
        file_ids.append(result.photo[-1].file_id)

    # 从文件系统发送文件
    image_from_pc = FSInputFile("image_from_pc.jpg")
    result = await message.answer_photo(
        image_from_pc,
        caption="Image from file on computer"
    )
    file_ids.append(result.photo[-1].file_id)

    # 通过链接发送文件
    image_from_url = URLInputFile("https://picsum.photos/seed/groosha/400/300")
    result = await message.answer_photo(
        image_from_url,
        caption="Image via link"
    )
    file_ids.append(result.photo[-1].file_id)
    await message.answer("Sent files:\n"+"\n".join(file_ids))
```

照片、视频和 GIF 的标题可以移到顶部：

```python
@dp.message(Command("gif"))
async def send_gif(message: Message):
    await message.answer_animation(
        animation="<gif file_id>",
        caption="I am today:",
        show_caption_above_media=True
    )
```

![媒体上方的标题](../images/ru/messages/caption_above_media.jpg)

## 下载文件 {: id="downloading-media" }

除了重新发送外，机器人还可以将媒体下载到自己的计算机/服务器。为此，
`Bot` 类型的对象具有 `download()` 方法。在下面的示例中，文件直接下载到文件系统，
但没有人阻止您在内存中保存到 BytesIO 对象，以便进一步传递到应用程序
（例如，pillow）。

```python
@dp.message(F.photo)
async def download_photo(message: Message, bot: Bot):
    await bot.download(
        message.photo[-1],
        destination=f"/tmp/{message.photo[-1].file_id}.jpg"
    )


@dp.message(F.sticker)
async def download_sticker(message: Message, bot: Bot):
    await bot.download(
        message.sticker,
        # 对于 Windows 路径需要调整
        destination=f"/tmp/{message.sticker.file_id}.webp"
    )
```

对于图像，我们使用了不是 `message.photo`，而是 `message.photo[-1]`，为什么？
照片在 Telegram 中的消息中以多个副本形式出现；这是同一图像的不同大小。
因此，如果我们取最后一个元素（索引 -1），我们处理的是最大可用照片大小。

!!! info "下载大文件"
    使用 Telegram Bot API 的机器人最多可以下载 [20 兆字节](https://core.telegram.org/bots/api#getfile) 大小的文件。
    如果您计划下载/上传大文件，最好查看与 Telegram Client API 交互的库，
    而不是 Telegram Bot API，例如，[Telethon](https://docs.telethon.dev/en/latest/index.html)
    或 [Pyrogram](https://docs.pyrogram.org/)。
    
    不是很多人知道，但客户端 API 不仅可以由普通帐户使用，还可以由
    [机器人](https://docs.telethon.dev/en/latest/concepts/botapi-vs-mtproto.html)使用。

    从 Bot API 版本 5.0 开始，您可以使用
    [自己的 Bot API 服务器](https://core.telegram.org/bots/api#using-a-local-bot-api-server)来处理大文件。

## 媒体组 {: id="albums" }

我们在 Telegram 中所说的"相册"（媒体组）实际上是具有共同 `media_group_id` 
的单独媒体消息，在客户端上以视觉方式"粘合"在一起。从版本 3.1 开始，
aiogram 有一个 [相册"收集器"](https://docs.aiogram.dev/en/latest/utils/media_group.html)，
我们现在将考虑它的工作原理。但首先，值得提到媒体组的几个特性：

* 您不能为其附加内联键盘或与其一起发送回复键盘。没有办法。根本不可能。
* 相册中的每个媒体文件都可以有自己的标题（caption）。如果只有一个媒体有标题，
那么它将被显示为整个相册的通用标题。
* 照片可以在一个相册中与视频混合，文档（Document）和音乐（Audio）不能与任何东西混合，
只能与相同类型的媒体混合。
* 相册中最多可以有 10（十）个媒体文件。

现在让我们看看如何在 aiogram 中做到这一点：

```python
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message
from aiogram.utils.media_group import MediaGroupBuilder

@dp.message(Command("album"))
async def cmd_album(message: Message):
    album_builder = MediaGroupBuilder(
        caption="Future album general caption"
    )
    album_builder.add(
        type="photo",
        media=FSInputFile("image_from_pc.jpg")
        # caption="Caption to specific media"

    )
    # 如果我们立即知道类型，那么使用特定的 add
    # 而不是通用的 add_<type>
    album_builder.add_photo(
        # 对于链接或 file_id，足以立即指定值
        media="https://picsum.photos/seed/groosha/400/300"
    )
    album_builder.add_photo(
        media="<your file_id>"
    )
    await message.answer_media_group(
        # 不要忘记调用 build()
        media=album_builder.build()
    )
```

结果：

![构建器的工作结果](../images/ru/messages/media_group_builder.png)

但下载相册就困难多了...如上所述，相册只是分组的单个消息，
这意味着它们也以不同的更新的形式到达机器人。可能不存在 100% 可靠的方式
一次性接收整个相册，但您可以尝试以最小的损失来做到这一点。
通常这是通过中间件完成的，我自己接收媒体组的实现可以在
[此链接](https://github.com/MasterGroosha/telegram-feedback-bot-topics/blob/master/bot/middlewares/albums_collector.py)
处找到。

## 服务（辅助）消息 {: id="service" }

Telegram 中的消息分为文本、媒体文件和服务（也称为辅助）。现在是时候讨论最后一个了。

![服务消息](../images/ru/messages/service_messages.png)

尽管它们看起来不寻常，与它们的交互是有限的，但这仍然是具有自己的 ID
甚至所有者的消息。值得注意的是，多年来服务消息的应用范围发生了变化，
现在您的机器人可能根本不会与它们一起工作，或者只是删除它们。

我们不会深入细节，而是考虑一个具体的例子：向新加入的参与者发送欢迎消息。
这样的服务消息将有一个 content_type 等于"new_chat_members"，但实际上这是一个
Message 对象，其中填充了相同名称的字段。

```python
@dp.message(F.new_chat_members)
async def somebody_added(message: Message):
    for user in message.new_chat_members:
        # full_name 属性立即获取名和姓
        # （在上面的屏幕截图中，用户没有姓氏）
        await message.reply(f"Hello, {user.full_name}")
```

![添加了多个用户](../images/ru/messages/multiple_add.png)

重要的是要记住，`message.new_chat_members` 是一个列表，因为一个用户可以立即添加多个参与者。
同时，不要混淆 `message.from_user` 和 `message.new_chat_members` 字段。
第一个是主体，即执行操作的人。第二个是操作的对象。
即，如果您看到一条消息说"Anna 添加了 Boris 和 Victor"，
那么 `message.from_user` 是关于 Anna 的信息，而 `message.new_chat_members` 列表
包含关于 Boris 和 Victor 的信息。

!!! warning "不要完全依赖服务消息！"
    关于添加（new_chat_members）和离开（left_chat_member）的服务消息有一个
    不愉快的特性：它们不可靠，即它们根本可能不会被创建。
    例如，当组中大约有 10,000 个参与者时，new_chat_members 消息不再创建，
    而 left_chat_member 则在 50 个时已经不创建（但在撰写本章时，
    我遇到了一个组，其中 left_chat_member 即使在 9 个参与者时也没有出现。
    半小时后，另一个人离开时它出现了）。

    随着 Bot API 5.0 的发布，开发人员有了一个更可靠的方式来查看
    任何大小的群组中的条目/退出，**以及频道中的条目/退出**。
    但我们下次再讨论这个。
