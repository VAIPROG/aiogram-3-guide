# Переводы учебника по aiogram 3.x

[Русский](VAIPROG.README.ru.md) · [English](VAIPROG.README.en.md) · [Українська](VAIPROG.README.uk.md) · [简体中文](VAIPROG.README.zh.md)

## Где читать учебник

**[Читать на русском](https://vai-rice.space/aiogram-3-guide/)**

[Русский](https://vai-rice.space/aiogram-3-guide/) · [English](https://vai-rice.space/aiogram-3-guide/en/) · [Українська](https://vai-rice.space/aiogram-3-guide/uk/) · [简体中文](https://vai-rice.space/aiogram-3-guide/zh/)

[master](https://github.com/VAIPROG/aiogram-3-guide/tree/master) · [Rich Messages](https://vai-rice.space/aiogram-3-guide/rich-messages/#buttons)

Для каждого языка есть все 15 основных страниц, оглавление блога и статья. Пропущенных страниц нет. Сборка и проверка ссылок прошли для 71 страницы сайта. Полноту текста ещё сверяем с русским оригиналом.

| Язык | Медиафайлы | В папке языка | Проверить общие |
|---|---:|---:|---:|
| [English](book_src/en/) | 97 | 41 | 56 |
| [Українська](book_src/uk/) | 96 | 16 | 80 |
| [简体中文](book_src/zh/) | 96 | 16 | 80 |

12 снимков показывают [ответы и форматирование](https://vai-rice.space/aiogram-3-guide/en/messages-text/#sending) в трёх переводах и обеих темах оформления.

Ещё 6 снимков Telegram Desktop показывают [выбор роли](https://vai-rice.space/aiogram-3-guide/en/blog/2026/02/topics-and-llm/#personas) после команды `/new` в обеих темах оформления.

Ещё 6 снимков показывают [команды с разными префиксами](https://vai-rice.space/aiogram-3-guide/messages-text/#prefixes) на трёх языках в светлой и тёмной темах.

В таблице посчитаны уникальные локальные изображения и видео в собранных страницах. Последний столбец показывает файлы вне папки языка. Часть можно оставить общей. Для кнопок и чек-листа в Rich Messages уже сняли 12 скриншотов в Telegram Desktop на тестовом сервере, по два сюжета в двух темах на трёх языках.

Следующими сверяем главы о текстовых и расширенных сообщениях и сокращённую статью о темах и LLM. Если заметили пропуск, приложите ссылку на раздел и цитату из оригинала. Для снимков укажите язык клиента и тему. Скройте личные данные.

[**Сообщить об ошибке**](https://github.com/VAIPROG/aiogram-3-guide/issues/new/choose)

`translation` · `screenshots` · `examples` · `preview` · `lang:ru` · `lang:en` · `lang:uk` · `lang:zh`

## Как проверить локально

```sh
python -m pip install -r requirements.txt
python -m mkdocs build --strict
python scripts/check_translations.py docs
python -m mkdocs serve
```

[localhost:8000](http://localhost:8000/)
