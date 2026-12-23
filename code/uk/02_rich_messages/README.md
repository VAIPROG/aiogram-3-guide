# [Rich Messages](../../../book_src/uk/rich-messages.md)

Запускайте з цього каталогу з Python 3.14 та aiogram 3.31 або новішим. Задайте в `TEST_BOT_TOKEN` токен бота з тестового середовища Telegram. Приклад працює лише з тестовим сервером.

```sh
python main.py
```

`/sendrich`, `/sendrichblocks`, `/sendrichbuttons`, `/sendrichedit`, `/sendricheditblocks`, `/sendrichstream`, `/sendrichstreamstop`, `/sendrichmedia`, `/sendrichmediafile`, `/sendrichmediafileid`, `/sendrichdoc`, `/sendrichdocblocks`

Надішліть `/sendrichdoc`, а потім `/sendrichdocblocks`. Обидві відповіді мають містити той самий PDF з однаковим підписом. Якщо видно лише файл, перевірте, де ви вказали `caption`.
