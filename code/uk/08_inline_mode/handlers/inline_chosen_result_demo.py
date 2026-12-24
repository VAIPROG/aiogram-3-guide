from aiogram import Router
from aiogram.types import ChosenInlineResult

router = Router()


@router.chosen_inline_result()
async def pagination_demo(
        chosen_result: ChosenInlineResult,
):
    print(
        f"За запитом «{chosen_result.query}» вибрано результат з ID {chosen_result.result_id}"
    )
