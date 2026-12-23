# alfest-instagram-tracker

Private Telegram reporting scaffold for @al.fest.

## Important limitation
This project does **not** log into Instagram and does **not** scrape Instagram.
The files `data/followers.json` and `data/following.json` are input snapshots.
Until a lawful, reliable source supplies complete current lists, the bot cannot
truthfully report daily unfollows or non-mutual follows. Empty files are only
placeholders and must not be treated as real account data.

## GitHub setup
1. Keep this repository **Private**.
2. Upload all files from this ZIP, preserving folders.
3. In Settings -> Secrets and variables -> Actions, add:
   - `TELEGRAM_BOT_TOKEN`: token from BotFather
   - `TELEGRAM_CHAT_ID`: your Telegram numeric chat ID
4. In Actions, enable workflows.
5. Run `Daily Telegram report` manually once to test.

GitHub Actions schedules are best-effort and can be delayed. This workflow
checks at both 08:00 and 09:00 UTC and sends only when local time in
Europe/Zurich is 10:00. No paid server is used.

The report code compares the two JSON lists and stores the previous follower
snapshot in the repository. It does not yet discover those lists automatically.
