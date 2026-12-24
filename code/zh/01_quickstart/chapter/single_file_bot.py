# 这个机器人可以单独运行。
import asyncio
from os import getenv

from aiogram import Bot, Dispatcher
from aiogram.types import Message

dp = Dispatcher()


@dp.message()
async def any_message(
        message: Message,
):
    await message.answer("Hello world!")


async def main():
    token = getenv("BOT_TOKEN")
    if not token:
        error = "未提供机器人令牌"
        raise ValueError(error)
    bot = Bot(token=token)

    print("正在启动机器人…")
    try:
        await dp.start_polling(bot)
    finally:
        print("机器人已停止")


if __name__ == '__main__':
    asyncio.run(main())
