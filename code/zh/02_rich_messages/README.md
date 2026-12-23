# [Rich Messages](../../../book_src/zh/rich-messages.md)

请在此目录中使用 Python 3.14 和 aiogram 3.31 或更高版本运行。把 Telegram 测试环境的机器人令牌设为环境变量 `TEST_BOT_TOKEN`。此示例仅连接测试服务器。

```sh
python main.py
```

`/sendrich`, `/sendrichblocks`, `/sendrichbuttons`, `/sendrichedit`, `/sendricheditblocks`, `/sendrichstream`, `/sendrichstreamstop`, `/sendrichmedia`, `/sendrichmediafile`, `/sendrichmediafileid`, `/sendrichdoc`, `/sendrichdocblocks`

依次发送 `/sendrichdoc` 和 `/sendrichdocblocks`。两条回复应包含同一个 PDF 和相同的说明文字。如果只能看到文件，请检查 `caption` 设置在哪一层。
