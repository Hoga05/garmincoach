import os, json, datetime as dt
from zoneinfo import ZoneInfo
from garminconnect import Garmin

now = dt.datetime.now(ZoneInfo("Europe/Vienna"))
today = now.date().isoformat()
g = Garmin(os.environ["GARMIN_EMAIL"], os.environ["GARMIN_PASSWORD"])
g.login()
out = {"updated": now.isoformat(), "date": today}

def tr(f):
    try:
        return f()
    except Exception as e:
        print("Fehler:", e)

s = tr(lambda: g.get_sleep_data(today))
if s:
    d = s.get("dailySleepDTO") or {}
    if d.get("sleepTimeSeconds"):
        out["sleep_h"] = round(d["sleepTimeSeconds"] / 3600, 1)
    out["sleep_score"] = ((d.get("sleepScores") or {}).get("overall") or {}).get("value")
r = tr(lambda: g.get_training_readiness(today))
if r:
    x = r[0] if isinstance(r, list) else r
    out["readiness"] = x.get("score")
h = tr(lambda: g.get_hrv_data(today))
if h:
    st = (h.get("hrvSummary") or {}).get("status")
    out["hrv_raw"] = st
    out["hrv"] = "low" if st in ("LOW", "UNBALANCED", "POOR") else "ok"
a = tr(lambda: g.get_activities_by_date((now - dt.timedelta(days=7)).date().isoformat(), today, "running")) or []
out["runs"] = [{"date": x["startTimeLocal"][:10], "km": round(x["distance"] / 1000, 2)} for x in a]

json.dump(out, open("data.json", "w"), indent=1)
