from typing import Union, Dict, Any

from aiogram.filters import BaseFilter
from aiogram.types import Message


class HasUsernamesFilter(BaseFilter):
    async def __call__(self, message: Message) -> Union[bool, Dict[str, Any]]:
        # Treat a missing list of entities as an empty list.
        entities = message.entities or []

        # Extract mentions using Telegram’s UTF-16 offsets.
        # See the section on entities in the chapter
        # on text messages.
        found_usernames = [
            item.extract_from(message.text) for item in entities
            if item.type == "mention"
        ]

        # Pass any mentions to the handler
        # as the usernames argument.
        if len(found_usernames) > 0:
            return {"usernames": found_usernames}
        # Skip the handler if there are no mentions.
        return False
