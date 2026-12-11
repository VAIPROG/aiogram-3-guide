import asyncio
from os import environ

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TEST

import rich_blocks
import rich_buttons
import rich_edit
import rich_edit_blocks
import rich_media
import rich_parse
import rich_send
import rich_stream


def dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_routers(
        rich_send.router,
        rich_blocks.router,
        rich_buttons.router,
        rich_edit.router,
        rich_edit_blocks.router,
        rich_stream.router,
        rich_media.router,
        rich_parse.router,
    )
    return dp


async def main() -> None:
    async with Bot(environ["TEST_BOT_TOKEN"], session=AiohttpSession(api=TEST)) as bot:
        await dispatcher().start_polling(bot, close_bot_session=False)


if __name__ == "__main__":
    asyncio.run(main())
