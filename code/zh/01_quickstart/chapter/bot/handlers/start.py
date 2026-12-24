from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(
        message: Message,
) -> None:
    await message.answer("你好！")


@router.message()
async def any_message(
        message: Message,
) -> None:
    await message.answer("我听不懂")
