import json, os, re, sys
import requests

# The film list VOX publishes for bots (it is linked from their robots.txt).
SITEMAP = "https://assets.voxcinemas.com/sitemap/sitemap.EG.xml"
FILM = "https://egy.voxcinemas.com/movies/"
FILE = "seen.json"
TOKEN = os.environ.get("TOKEN", "").strip()
CHAT_ID = os.environ.get("CHAT_ID", "").strip()


def send(text):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      data={"chat_id": CHAT_ID, "text": text}, timeout=20)
    if not r.ok:
        sys.exit(f"Telegram error {r.status_code}: {r.json().get('description')}")


def title(slug):
    return slug.replace("-", " ").title()


r = requests.get(SITEMAP, timeout=30, headers={"User-Agent": "vox-film-alert/1.0 (personal use)"})
r.raise_for_status()
films = sorted(set(re.findall(r"voxcinemas\.com/movies/([a-z0-9-]+)", r.text)) - {"whatson", "comingsoon"})
print("Films found:", len(films))
if len(films) < 3:
    sys.exit("Too few films: the sitemap may have changed.")

if not TOKEN or not CHAT_ID:
    sys.exit("The film list works. Now add the TOKEN and CHAT_ID secrets.")

seen = json.load(open(FILE)) if os.path.exists(FILE) else None
if seen is None:
    send(f"✅ El bot shaghal. {len(films)} film 3ala VOX delwa2ty:\n" + "\n".join("- " + title(f) for f in films))
else:
    for f in films:
        if f not in seen:
            alarm = "🚨🚨 SECRET WARS NEZEL 3ALA VOX! 🚨🚨" if "secret-wars" in f else "🎬 Film gdeed 3ala VOX:"
            send(f"{alarm}\n{title(f)}\n{FILM}{f}")
            print("New:", f)

with open(FILE, "w") as out:
    json.dump(sorted(set(films) | set(seen or [])), out, indent=1)
