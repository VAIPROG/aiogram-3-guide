# [Rich Messages](../../../book_src/en/rich-messages.md)

Run from this directory with Python 3.14 and aiogram 3.31 or later. Set `TEST_BOT_TOKEN` to a bot token from the Telegram test environment. The example uses the test server only.

```sh
python main.py
```

`/sendrich`, `/sendrichblocks`, `/sendrichbuttons`, `/sendrichedit`, `/sendricheditblocks`, `/sendrichstream`, `/sendrichstreamstop`, `/sendrichmedia`, `/sendrichmediafile`, `/sendrichmediafileid`, `/sendrichdoc`, `/sendrichdocblocks`

Send `/sendrichdoc` and then `/sendrichdocblocks`. Both replies should show the same PDF and caption. If the PDF appears without its label, check where you set `caption`.
