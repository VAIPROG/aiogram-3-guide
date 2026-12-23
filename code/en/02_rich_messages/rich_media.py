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
# HTTP Cats Gallery

Several images inside a single rich message, each with a description and a caption.

**204 No Content** — the server successfully processed the request, but there is no content to send in the response body. The client stays on the current page and, if necessary, updates data based on the response headers.

![](https://http.cat/images/204.jpg "HTTP 204 No Content")

**301 Moved Permanently** — the requested resource has permanently moved to the address from the `Location` header. All future requests and bookmarks should be directed there, and search engines will update links over time.

![](https://http.cat/images/301.jpg "HTTP 301 Moved Permanently")

**418 I'm a teapot** — a joke status code from the April Fools' RFC 2324: a teapot server refuses to brew coffee. Not used in real APIs, but lives on as a beloved Easter egg.

![](https://http.cat/images/418.jpg "HTTP 418 I am a Teapot")

You can continue the text below the gallery: headings, lists, and everything else work as usual.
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
        markdown='![](tg://photo?id=logo "Logo")',
        media=[InputRichMessageMedia(
            id="logo", media=InputMediaPhoto(media=FSInputFile(ASSETS / "logo.png")),
        )],
    ))


@router.message(Command("sendrichdoc"))
async def send_notes(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://document?id=notes "Release notes v4.2.0")',
        media=[InputRichMessageMedia(
            id="notes",
            media=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        )],
    ))


@router.message(Command("sendrichmediafileid"))
async def reuse_photo(message: Message):
    source = message.reply_to_message
    if source is None or not source.photo:
        await message.answer("Reply to a photo with /sendrichmediafileid.")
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
        caption=RichBlockCaption(text="Release notes v4.2.0"),
    )
    await message.answer_rich(rich_message=InputRichMessage(blocks=[document]))
