# ai-news-bot

Reads a few AI news RSS feeds and posts new items to a Telegram channel. Runs every 3 hours with GitHub Actions.

Setup: add repo secrets `BOT_TOKEN` (Telegram bot token) and `CHANNEL_ID` (for example `@my_ai_news`), then run the post-ai-news workflow once from the Actions tab.
