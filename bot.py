import json
import os
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

TZ = ZoneInfo("Europe/Zurich")
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=data
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        response.read()

def load_names(filename):
    path = Path(filename)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
            raise ValueError("Expected a JSON array of Instagram usernames.")
        return {x.strip().lstrip("@").lower() for x in data if x.strip()}
    except Exception as exc:
        raise RuntimeError(f"Could not read {filename}: {exc}") from exc

def main():
    now = datetime.now(TZ)
    # GitHub Actions runs at 08:00 and 09:00 UTC to cover Swiss winter/summer time.
    # Only send when the local Swiss hour is 10.
    if now.hour != 10:
        print(f"Not 10:00 in Switzerland ({now:%H:%M}); skipping.")
        return

    followers = load_names("data/followers.json")
    following = load_names("data/following.json")

    if followers is None or following is None:
        send(
            "Instagram Tracker — @al.fest\n\n"
            "Бот подключён, но источник списков Instagram ещё не настроен.\n"
            "Без достоверных списков подписчиков и подписок нельзя определить "
            "отписки или невзаимные подписки. Этот бот пока НЕ сканирует Instagram автоматически."
        )
        return

    previous_path = Path("data/previous_followers.json")
    previous = load_names(str(previous_path)) if previous_path.exists() else None

    non_mutual = sorted(following - followers)
    new_followers = sorted(followers - previous) if previous is not None else []
    unfollowed = sorted(previous - followers) if previous is not None else []

    lines = [
        "Ежедневный отчёт @al.fest",
        f"Дата: {now:%d.%m.%Y %H:%M} (Швейцария)",
        f"Подписчики в сохранённом списке: {len(followers)}",
        f"Подписки в сохранённом списке: {len(following)}",
        f"Невзаимные подписки: {len(non_mutual)}",
        f"Новые подписчики с прошлого снимка: {len(new_followers)}",
        f"Отписались с прошлого снимка: {len(unfollowed)}",
    ]
    if previous is None:
        lines.append("\nЭто первый снимок: историю отписок можно начать только после появления предыдущего списка.")
    if non_mutual:
        lines.append("\nНе подписаны в ответ:\n" + "\n".join("@" + x for x in non_mutual[:100]))
    if unfollowed:
        lines.append("\nОтписались:\n" + "\n".join("@" + x for x in unfollowed[:100]))

    send("\n".join(lines))

    Path("data").mkdir(exist_ok=True)
    previous_path.write_text(
        json.dumps(sorted(followers), ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

if __name__ == "__main__":
    main()
