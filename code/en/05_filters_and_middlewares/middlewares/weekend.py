from datetime import datetime
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery


def _is_weekend() -> bool:
    # Saturday is 5 and Sunday is 6.
    return datetime.utcnow().weekday() in (5, 6)


# Inner middleware runs after message filters.
class WeekendMessageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        # Continue on weekdays.
        if not _is_weekend():
            return await handler(event, data)
        # On weekends, returning None stops processing.


# Outer middleware runs before callback filters.
class WeekendCallbackMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        # Continue on weekdays.
        if not _is_weekend():
            return await handler(event, data)
        # On weekends, acknowledge the callback here and stop.
        await event.answer(
            "Check-in is unavailable on weekends.",
            show_alert=True
        )
        return
