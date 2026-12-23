from pathlib import Path
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    FSInputFile, InputMediaDocument, InputMediaPhoto, InputRichBlockDocument,
    InputRichMessage, InputRichMessageMedia, Message, RichBlockCaption,
)

ASSETS = Path(__file__).resolve().parents[2] / "02_rich_messages/bot/assets"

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

@router.message(Command("sendrichmediafile"))
async def send_logo(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://photo?id=logo "标志")',
        media=[InputRichMessageMedia(
            id="logo", media=InputMediaPhoto(media=FSInputFile(ASSETS / "logo.png")),
        )],
    ))


@router.message(Command("sendrichdoc"))
async def send_notes(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://document?id=notes "4.2.0 版本说明")',
        media=[InputRichMessageMedia(
            id="notes",
            media=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        )],
    ))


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


@router.message(Command("sendrichdocblocks"))
async def send_notes_blocks(message: Message):
    document = InputRichBlockDocument(
        document=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        caption=RichBlockCaption(text="4.2.0 版本说明"),
    )
    await message.answer_rich(rich_message=InputRichMessage(blocks=[document]))
