# Getting Started with aiogram

[quickstart](../../../book_src/en/quickstart.md)

## [Your first bot](chapter/)

The examples in the chapter use Python 3.14. Run the commands below from this directory. The older bot.py example uses a different configuration.

```sh
cd chapter
uv sync
```

For the single-file bot, set the `BOT_TOKEN` environment variable and run `uv run single_file_bot.py`. Stop it with Ctrl+C before starting the second bot.

For the second bot, copy `settings.example.toml` to `settings.toml`, replace the sample token and run `uv run python -m bot`. Try `/start` and then send a regular message.
