# aiogram 3.x 教程翻译进度

[Русский](VAIPROG.README.ru.md) · [English](VAIPROG.README.en.md) · [Українська](VAIPROG.README.uk.md) · [简体中文](VAIPROG.README.zh.md)

## 在线预览

[Русский](https://vai-rice.space/aiogram-3-guide/gh-branch/main/) · [English](https://vai-rice.space/aiogram-3-guide/gh-branch/main/en/) · [Українська](https://vai-rice.space/aiogram-3-guide/gh-branch/main/uk/) · [简体中文](https://vai-rice.space/aiogram-3-guide/gh-branch/main/zh/)

[main · 29685d7](https://github.com/VAIPROG/aiogram-3-guide/tree/29685d731493dc23427c2f01af8ca1a32a4471b9) · [Rich Messages](https://vai-rice.space/aiogram-3-guide/gh-branch/main/zh/rich-messages/#buttons)

三个译本均包含全部 15 个主要页面、博客目录和文章，没有缺页。全站 71 个页面已通过构建和链接检查。译文仍在逐段对照俄文原文校对。

| 语言 | 媒体文件总数 | 语言专属目录中的文件 | 待检查的共用文件 |
|---|---:|---:|---:|
| [English](book_src/en/) | 94 | 34 | 60 |
| [Українська](book_src/uk/) | 93 | 6 | 87 |
| [简体中文](book_src/zh/) | 93 | 6 | 87 |

表中统计的是构建后各语言页面引用的本地图片和视频，重复引用只计一次。最后一列是语言专属目录以外的文件，部分文件可以继续共用。富消息章节的按钮和检查清单示例已在测试服务器上用 Telegram Desktop 重新截图，三种语言各有浅色和深色两个版本，共 12 张。

接下来将核对文本消息、富消息两章以及关于话题与大语言模型的精简版文章。反馈遗漏时，请附上章节链接和原文片段。报告截图问题时，请注明客户端语言和主题，并遮盖个人信息。

[**反馈问题**](https://github.com/VAIPROG/aiogram-3-guide/issues/new/choose)

`translation` · `screenshots` · `examples` · `preview` · `lang:ru` · `lang:en` · `lang:uk` · `lang:zh`

## 本地检查

```sh
python -m pip install -r requirements.txt
python -m mkdocs build --strict
python scripts/check_translations.py docs
python -m mkdocs serve
```

[localhost:8000](http://localhost:8000/)
