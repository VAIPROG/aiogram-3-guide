# aiogram 快速入门

[quickstart](../../../book_src/zh/quickstart.md)

## [第一个机器人](chapter/)

本章示例使用 Python 3.14。请在当前目录下运行以下命令。旧版 bot.py 使用另一套配置。

```sh
cd chapter
uv sync
```

设置环境变量 `BOT_TOKEN`，然后执行 `uv run single_file_bot.py`。运行第二个机器人前，按 Ctrl+C 停止第一个。

将 `settings.example.toml` 复制为 `settings.toml`，替换示例令牌，然后执行 `uv run python -m bot`。先发送 `/start`，再发送一条普通消息。
