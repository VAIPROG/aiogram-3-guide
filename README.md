# Пишем Telegram-ботов c aiogram 3.x 

> [!NOTE]
> Это форк [учебника MasterGroosha](https://github.com/MasterGroosha/aiogram-3-guide) от VAIPROG. [О форке и ходе перевода](VAIPROG.README.ru.md)

**Языки README:** [RU](README.md) · [EN](README.en.md) · [UK](README.uk.md) · [ZH](README.zh.md)

Перед вами книга по разработке Telegram-ботов на языке Python с использованием фреймворка **[aiogram 3.x](https://github.com/aiogram/aiogram/tree/dev-3.x)** (актуальная база примеров: **3.27.0+**).

**[Читать на русском](https://vai-rice.space/aiogram-3-guide/)**

Исходные тексты ко всем главам расположены [в папке code](https://github.com/VAIPROG/aiogram-3-guide/tree/master/code).

Предыдущие версии:
* aiogram 2.x (2019-2021): https://mastergroosha.github.io/aiogram-2-guide/
* pyTelegramBotAPI (2015-2019): https://mastergroosha.github.io/telegram-tutorial/

Переводы на английский, украинский и упрощённый китайский поддерживает [VAIPROG](https://github.com/VAIPROG) · [Telegram](https://t.me/VAI_Programmer)

Книга собрана с помощью [mkdocs-material](https://squidfunk.github.io/mkdocs-material/).

Для локальной установки зависимостей можно использовать `pip` или `uv`.

### Быстрый старт (pip)

```bash
python -m pip install -r requirements.txt
mkdocs build --strict
python scripts/check_translations.py
```

### Быстрый старт (uv)

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
mkdocs build --strict
python scripts/check_translations.py
```
