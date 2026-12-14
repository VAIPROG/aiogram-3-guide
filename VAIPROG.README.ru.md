# Переводы учебника по aiogram 3.x

[Русский](VAIPROG.README.ru.md) · [English](VAIPROG.README.en.md) · [Українська](VAIPROG.README.uk.md) · [简体中文](VAIPROG.README.zh.md)

## Превью перевода

[Русский](https://vai-rice.space/aiogram-3-guide/gh-branch/main/) · [English](https://vai-rice.space/aiogram-3-guide/gh-branch/main/en/) · [Українська](https://vai-rice.space/aiogram-3-guide/gh-branch/main/uk/) · [简体中文](https://vai-rice.space/aiogram-3-guide/gh-branch/main/zh/)

[main · 29685d7](https://github.com/VAIPROG/aiogram-3-guide/tree/29685d731493dc23427c2f01af8ca1a32a4471b9) · [Rich Messages](https://vai-rice.space/aiogram-3-guide/gh-branch/main/rich-messages/#buttons)

Для каждого языка есть все 15 основных страниц, оглавление блога и статья. Пропущенных страниц нет. Сборка и проверка ссылок прошли для 71 страницы сайта. Полноту текста ещё сверяем с русским оригиналом.

| Язык | Медиафайлы | В папке языка | Проверить общие |
|---|---:|---:|---:|
| [English](book_src/en/) | 94 | 34 | 60 |
| [Українська](book_src/uk/) | 93 | 6 | 87 |
| [简体中文](book_src/zh/) | 93 | 6 | 87 |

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
