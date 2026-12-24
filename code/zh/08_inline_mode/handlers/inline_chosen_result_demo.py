from aiogram import Router
from aiogram.types import ChosenInlineResult

router = Router()


@router.chosen_inline_result()
async def pagination_demo(
        chosen_result: ChosenInlineResult,
):
    print(
        f"用户搜索了“{chosen_result.query}”，选择的结果 ID 为 {chosen_result.result_id}"
    )
