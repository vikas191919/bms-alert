import os, re, json, time
from curl_cffi import requests

BOT_NAME = "BMS Seat Alert"
URL = "https://in.bookmyshow.com/cinemas/hyderabad/allu-cinemas-kokapet/buytickets/ALUC/20261217"
MOVIE = r"avengers\W{1,6}doomsday"
TOKEN = os.environ.get("BOT_TOKEN", "PASTE_BOT_TOKEN_HERE")
CHAT_ID = os.environ.get("CHAT_ID", "PASTE_CHAT_ID_HERE")
STATE = "state.json"

def send(text):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      data={"chat_id": CHAT_ID, "text": text}, timeout=30)
    except Exception as e:
        print("Telegram error:", e)

def load():
    try:
        with open(STATE) as f:
            return json.load(f)
    except Exception:
        return None

def save(s):
    with open(STATE, "w") as f:
        json.dump(s, f)

def check():
    s = load()
    if s is None:
        s = {"times": [], "listed": False, "failed": False}
        send(BOT_NAME + " started. Watching Avengers: Doomsday at Allu Cinemas Kokapet for 17 Dec.")
    try:
        r = requests.get(URL, impersonate="chrome", timeout=30)
        html = r.text
        if r.status_code != 200 or len(html) < 3000:
            raise Exception("status " + str(r.status_code))
    except Exception as e:
        print("Check failed:", e)
        if not s["failed"]:
            send(BOT_NAME + ": check failed (" + str(e) + "). BookMyShow may be blocking the tool.")
            s["failed"] = True
        save(s)
        return
    s["failed"] = False
    m = re.search(MOVIE, html, re.I)
    if not m:
        print("Movie not listed yet")
        save(s)
        return
    found = re.findall(r"\b\d{1,2}:\d{2}\s?[AP]M\b", html[m.start():m.start() + 4000], re.I)
    times = {t.upper().replace(" ", "") for t in found}
    new = times - set(s["times"])
    if not s["listed"]:
        send("Avengers: Doomsday shows are now open!\nTimes: " + (", ".join(sorted(times)) or "check the app") + "\n" + URL)
    elif new:
        send("New show added: " + ", ".join(sorted(new)) + "\n" + URL)
    s["listed"] = True
    s["times"] = sorted(times | set(s["times"]))
    save(s)
    print("Checked OK")

if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS"):
        check()
    else:
        while True:
            check()
            time.sleep(300)
