"""Publishes the next unposted Reel with Instagram's official API. Standard library only.

Needs: IG_TOKEN (Instagram access token), VIDEO_BASE_URL (where docs/ is served).
Run with --dry-run to see what would be posted without contacting Instagram.
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request, urllib.error

API = "https://graph.facebook.com/v26.0"  # Meta "Unified login" system user token
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
TAGS = "#javascript #coding #programming #webdevelopment #learntocode"

def call(method, path, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    data = urllib.parse.urlencode(params)
    url = f"{API}/{path}"
    req = (urllib.request.Request(url, data=data.encode()) if method == "POST"
           else urllib.request.Request(f"{url}?{data}"))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Instagram refused the request ({e.code}): {e.read().decode()[:600]}")

def account_id():
    """The Instagram account this token was given access to."""
    found = call("GET", "me/assigned_instagram_accounts", fields="id,username").get("data", [])
    match = [a for a in found if a.get("username") == "shiploopdev"]
    if not match:
        raise SystemExit(f"@shiploopdev is not assigned to this token. Found: {found}")
    return match[0]["id"]

def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default

def main():
    dry = "--dry-run" in sys.argv
    puzzles = load("puzzles.json", [])
    posted = load("posted.json", [])
    today = datetime.datetime.now(IST).date().isoformat()
    if any(x["date"] == today for x in posted):
        return print("Already posted today.")
    done = {x["id"] for x in posted}
    item = next((p for p in puzzles if p["id"] not in done), None)
    if not item:
        return print("Queue is empty. Add puzzles to puzzles.json and run generate.py.")
    caption = f"Can you solve it in 5 seconds? {item['code']}\nComment your answer before the timer ends.\n\n{TAGS}"
    if dry:
        return print(f"Would post docs/{item['id']}.mp4\n{caption}")

    video_url = f"{os.environ['VIDEO_BASE_URL'].rstrip('/')}/{item['id']}.mp4"
    user_id = account_id()
    container = call("POST", f"{user_id}/media", media_type="REELS",
                     video_url=video_url, caption=caption, share_to_feed="true")["id"]
    for _ in range(30):
        status = call("GET", container, fields="status_code,status")
        if status["status_code"] == "FINISHED":
            break
        if status["status_code"] in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram could not process the video: {status}")
        time.sleep(20)
    else:
        raise SystemExit("Instagram was still processing after 10 minutes.")
    media_id = call("POST", f"{user_id}/media_publish", creation_id=container)["id"]
    posted.append({"id": item["id"], "date": today, "media_id": media_id})
    with open("posted.json", "w", encoding="utf-8") as f:
        json.dump(posted, f, indent=1)
    print("Posted", item["id"], media_id)

    # Likes and comments so far, so you can see which puzzles work.
    for x in posted:
        try:
            m = call("GET", x["media_id"], fields="like_count,comments_count")
            print(f"{x['date']}  {x['id']}: {m.get('like_count', 0)} likes, {m.get('comments_count', 0)} comments")
        except SystemExit as e:
            print(x["id"], e)

if __name__ == "__main__":
    main()
