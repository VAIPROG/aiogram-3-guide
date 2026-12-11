from aiogram import F, Router
from aiogram.types import Message

router = Router(name="rich_parse")


def flatten_text(node) -> str:
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(flatten_text(item) for item in node)
    # У кастомних емодзі немає вкладеного text, натомість є альтернативний текст
    if getattr(node, "type", None) == "custom_emoji":
        return node.alternative_text
    if getattr(node, "type", None) == "button":
        return flatten_text(node.button.text)
    return flatten_text(getattr(node, "text", None))


@router.message(F.rich_message)
async def on_rich_message(
        message: Message,
) -> None:
    blocks = message.rich_message.blocks

    stats = "\n".join(f"• {block.type}" for block in blocks)

    headings = [
        flatten_text(block.text)
        for block in blocks
        if block.type == "heading"
    ]

    table = next((b for b in blocks if b.type == "table"), None)

    lines = [
        f"Rich Message з {len(blocks)} блоків.",
        f"Склад: {stats}",
    ]
    if headings:
        toc = "\n".join(f"• {title}" for title in headings)
        lines.append(f"\nЗаголовки:\n{toc}")
    if table is not None:
        first_row = " | ".join(flatten_text(cell.text) for cell in table.cells[0])
        lines.append(f"\nПерший рядок таблиці: {first_row}")

    await message.answer("\n".join(lines))
