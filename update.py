"""Rulează zilnic (cron / GitHub Actions). Scrie ../app/data.json cu meciurile zilei, probabilități și analize.
Variabile de mediu: APIFOOTBALL_KEY (api-football.com), ANTHROPIC_API_KEY (opțional, pentru analize)."""
import os, json, datetime, requests

KEY = os.environ["APIFOOTBALL_KEY"]
LEAGUES = {39: "Premier League", 140: "La Liga", 135: "Serie A", 78: "Bundesliga", 61: "Ligue 1", 283: "Superliga România"}
SEASON = 2026
DAYS = 3  # azi + următoarele zile
H = {"x-apisports-key": KEY}
BASE = "https://v3.football.api-sports.io"

def get(path, **p):
    r = requests.get(f"{BASE}/{path}", headers=H, params=p, timeout=30)
    r.raise_for_status()
    return r.json().get("response", [])

def analiza(m):
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return ""
    import anthropic
    c = anthropic.Anthropic()
    prompt = (f"Scrie în română o analiză de 3-4 propoziții pentru meciul {m['home']} - {m['away']} ({m['league']}). "
              f"Probabilități: {m['home']} {m['p_home']}%, egal {m['p_draw']}%, {m['away']} {m['p_away']}%. "
              f"Sfat statistic: {m['advice']}. Forma ultimelor meciuri: {m['form_home']} vs {m['form_away']}. "
              "Folosește doar aceste date, nu inventa accidentări sau statistici. Spune clar că e o estimare, nu o garanție.")
    r = c.messages.create(model="claude-sonnet-5-5", max_tokens=300, messages=[{"role": "user", "content": prompt}])
    return r.content[0].text

out = []
for d in range(DAYS):
    day = (datetime.date.today() + datetime.timedelta(days=d)).isoformat()
    for lid, lname in LEAGUES.items():
        for fx in get("fixtures", date=day, league=lid, season=SEASON):
            pr = get("predictions", fixture=fx["fixture"]["id"])
            if not pr:
                continue
            p = pr[0]
            pc = p["predictions"]["percent"]
            m = {"id": fx["fixture"]["id"], "date": fx["fixture"]["date"], "league": lname,
                 "home": fx["teams"]["home"]["name"], "away": fx["teams"]["away"]["name"],
                 "p_home": int(pc["home"].strip("%")), "p_draw": int(pc["draw"].strip("%")), "p_away": int(pc["away"].strip("%")),
                 "advice": p["predictions"].get("advice") or "",
                 "form_home": p["teams"]["home"]["league"].get("form", ""), "form_away": p["teams"]["away"]["league"].get("form", "")}
            m["analysis"] = analiza(m)
            out.append(m)

out.sort(key=lambda m: m["date"])
path = os.path.join(os.path.dirname(__file__), "..", "app", "data.json")
json.dump({"updated": datetime.datetime.utcnow().isoformat() + "Z", "matches": out}, open(path, "w"), ensure_ascii=False, indent=1)
print(len(out), "meciuri salvate")
