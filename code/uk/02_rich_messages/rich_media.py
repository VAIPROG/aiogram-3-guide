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

@router.message(Command("sendrichmediafile"))
async def send_logo(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://photo?id=logo "Логотип")',
        media=[InputRichMessageMedia(
            id="logo", media=InputMediaPhoto(media=FSInputFile(ASSETS / "logo.png")),
        )],
    ))


@router.message(Command("sendrichdoc"))
async def send_notes(message: Message):
    await message.answer_rich(rich_message=InputRichMessage(
        markdown='![](tg://document?id=notes "Зміни у версії 4.2.0")',
        media=[InputRichMessageMedia(
            id="notes",
            media=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        )],
    ))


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


@router.message(Command("sendrichdocblocks"))
async def send_notes_blocks(message: Message):
    document = InputRichBlockDocument(
        document=InputMediaDocument(media=FSInputFile(ASSETS / "release-notes.pdf")),
        caption=RichBlockCaption(text="Зміни у версії 4.2.0"),
    )
    await message.answer_rich(rich_message=InputRichMessage(blocks=[document]))
