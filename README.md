Twitter Bot — Minimal example (safe-to-share)

This repository contains a minimal Twitter bot example using Tweepy. It is designed so you can safely share the code on GitHub without leaking your API keys.

Core features (example behaviors)
- follow_back: follows users who follow you but you don't follow back
- engage_with_keywords: favorite and retweet recent tweets that match keywords
- reply_to_keyword: reply to recent tweets matching a keyword

Safety defaults
- DRY_RUN is True by default. The script prints what it would do instead of performing write actions.
- Credentials are loaded from environment variables (or a `.env` file). No credentials are stored in the repository by default.

Quick start (local testing)

1) Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate
```

2) Install dependencies:

```bash
pip install -r requirements.txt
```

3) Copy `.env.example` to `.env` and fill in your Twitter API keys:

```bash
cp .env.example .env
# then open .env and paste your credentials
```

4) Run the script in simulation mode (default):

```bash
python twitter_bot.py
```

5) To enable real actions (be careful): set `TW_DRY_RUN=0` in your `.env` or export the variable before running:

```bash
# in .env: TW_DRY_RUN=0
# or in shell:
export TW_DRY_RUN=0
python twitter_bot.py
```


License / Disclaimer

This code is an educational example. Use responsibly. I am not responsible for any account actions or policy violations resulting from running the bot.

