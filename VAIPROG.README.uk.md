# Стан перекладів підручника з aiogram 3.x

[Русский](VAIPROG.README.ru.md) · [English](VAIPROG.README.en.md) · [Українська](VAIPROG.README.uk.md) · [简体中文](VAIPROG.README.zh.md)

## Попередній перегляд

[Русский](https://vai-rice.space/aiogram-3-guide/gh-branch/main/) · [English](https://vai-rice.space/aiogram-3-guide/gh-branch/main/en/) · [Українська](https://vai-rice.space/aiogram-3-guide/gh-branch/main/uk/) · [简体中文](https://vai-rice.space/aiogram-3-guide/gh-branch/main/zh/)

[main · 29685d7](https://github.com/VAIPROG/aiogram-3-guide/tree/29685d731493dc23427c2f01af8ca1a32a4471b9) · [Rich Messages](https://vai-rice.space/aiogram-3-guide/gh-branch/main/uk/rich-messages/#buttons)

Кожною мовою доступні всі 15 основних сторінок, зміст блогу та стаття. Пропущених сторінок немає. Збірка й перевірка посилань пройшли для 71 сторінки сайту. Тексти ще звіряємо з російським оригіналом.

| Мова | Медіафайли | У теці мови | Спільні файли для перевірки |
|---|---:|---:|---:|
| [English](book_src/en/) | 94 | 34 | 60 |
| [Українська](book_src/uk/) | 93 | 6 | 87 |
| [简体中文](book_src/zh/) | 93 | 6 | 87 |

У таблиці пораховано унікальні локальні зображення й відео на зібраних сторінках. Файли поза текою мови потрібно переглянути. Частину можна залишити спільною. Для кнопок і контрольного списку в розділі про розширені повідомлення вже зробили 12 знімків у Telegram Desktop на тестовому сервері. Це два приклади у двох темах трьома мовами.

Далі звіримо розділи про текстові й розширені повідомлення та скорочену статтю про теми й LLM. Якщо знайдете пропуск, додайте посилання на розділ і цитату з оригіналу. Для знімків укажіть мову клієнта й тему та приховайте особисті дані.

[**Повідомити про помилку**](https://github.com/VAIPROG/aiogram-3-guide/issues/new/choose)

`translation` · `screenshots` · `examples` · `preview` · `lang:ru` · `lang:en` · `lang:uk` · `lang:zh`

## Локальна перевірка

```sh
python -m pip install -r requirements.txt
python -m mkdocs build --strict
python scripts/check_translations.py docs
python -m mkdocs serve
```

[localhost:8000](http://localhost:8000/)
