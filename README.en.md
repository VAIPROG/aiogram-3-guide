# Writing Telegram Bots with aiogram 3.x

[Preview and translation status](VAIPROG.README.en.md)

**README languages:** [RU](README.md) · [EN](README.en.md) · [UK](README.uk.md) · [ZH](README.zh.md)

This is a book on developing Telegram bots in Python using the **[aiogram 3.x](https://github.com/aiogram/aiogram/tree/dev-3.x)** framework (current example baseline: **3.27.0+**).

You can find the book here: https://mastergroosha.github.io/aiogram-3-guide/  
The source texts for all chapters are located [in the code folder](https://github.com/MasterGroosha/aiogram-3-guide/tree/master/code).

Previous versions:
* aiogram 2.x (2019-2021): https://mastergroosha.github.io/aiogram-2-guide/
* pyTelegramBotAPI (2015-2019): https://mastergroosha.github.io/telegram-tutorial/

English, Ukrainian and Simplified Chinese translations are maintained by [VAIPROG](https://github.com/VAIPROG) · [Telegram](https://t.me/VAI_Programmer)

The book is built using [mkdocs-material](https://squidfunk.github.io/mkdocs-material/).

For local dependency setup, both `pip` and `uv` are supported.

### Quick start (pip)

```bash
python -m pip install -r requirements.txt
mkdocs build --strict
python scripts/check_translations.py
```

### Quick start (uv)

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
mkdocs build --strict
python scripts/check_translations.py
```
