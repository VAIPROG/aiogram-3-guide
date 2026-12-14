# aiogram 3.x guide translation status

[Русский](VAIPROG.README.ru.md) · [English](VAIPROG.README.en.md) · [Українська](VAIPROG.README.uk.md) · [简体中文](VAIPROG.README.zh.md)

## Preview

[Русский](https://vai-rice.space/aiogram-3-guide/gh-branch/main/) · [English](https://vai-rice.space/aiogram-3-guide/gh-branch/main/en/) · [Українська](https://vai-rice.space/aiogram-3-guide/gh-branch/main/uk/) · [简体中文](https://vai-rice.space/aiogram-3-guide/gh-branch/main/zh/)

[main · 29685d7](https://github.com/VAIPROG/aiogram-3-guide/tree/29685d731493dc23427c2f01af8ca1a32a4471b9) · [Rich Messages](https://vai-rice.space/aiogram-3-guide/gh-branch/main/en/rich-messages/#buttons)

Each translation includes all 15 core pages, the blog index and the article. No pages are missing. The build and link checks passed for 71 pages across the site. Comparison with the Russian text is still in progress.

| Language | Media files | Language-specific folder | Shared files to review |
|---|---:|---:|---:|
| [English](book_src/en/) | 94 | 34 | 60 |
| [Українська](book_src/uk/) | 93 | 6 | 87 |
| [简体中文](book_src/zh/) | 93 | 6 | 87 |

The table counts distinct local images and videos referenced by the built pages. Files outside the language folder need review. Some can stay shared. The Rich Messages buttons and checklist already have 12 new Telegram Desktop captures from the test server, covering two examples in both themes across three languages.

Next up are text messages, Rich Messages and the abridged article on topics and LLMs. To report an omission, link the section and quote the source. For screenshots, include the client language and theme and redact private information.

[**Report a problem**](https://github.com/VAIPROG/aiogram-3-guide/issues/new/choose)

`translation` · `screenshots` · `examples` · `preview` · `lang:ru` · `lang:en` · `lang:uk` · `lang:zh`

## Check locally

```sh
python -m pip install -r requirements.txt
python -m mkdocs build --strict
python scripts/check_translations.py docs
python -m mkdocs serve
```

[localhost:8000](http://localhost:8000/)
