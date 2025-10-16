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

Preparing this repo for GitHub (keep secrets out)

- Never commit your `.env` file. Add `.env` to `.gitignore` before committing.
- Include `.env.example` (already present) with placeholder values so others know which variables to set.
- If you accidentally committed secrets, remove them immediately and rotate the keys. To stop tracking a committed `.env` file:

```bash
git rm --cached .env
git commit -m "Stop tracking .env"
```

If secrets were pushed to a public repository, removing the file from the latest commit is not enough — you'll need to purge history (tools: `git filter-repo` or BFG Repo-Cleaner) and then rotate any exposed keys.

Recommendations for sharing on GitHub

- Keep `DRY_RUN` default True in the repo so newcomers don't accidentally perform live actions.
- Provide a clear `.env.example` and setup instructions (already included).
- Use GitHub Secrets + Actions for CI jobs that need real credentials instead of storing keys in the repo.

Further improvements (optional)

- Add a small CLI (argparse) to toggle modes (`--dry-run` / `--live`).
- Add persistent storage (SQLite) to record which tweets/users you've already processed and avoid duplicates.
- Implement robust rate-limit handling and exponential backoff.

License / Disclaimer

This code is an educational example. Use responsibly. I am not responsible for any account actions or policy violations resulting from running the bot.

If you want, I can:
- Add `.gitignore` entry for `.env` (if not present).
- Add a CLI flag to switch between dry-run and live mode.
- Help remove accidentally committed keys from your git history.

Tell me which of those you'd like next.
