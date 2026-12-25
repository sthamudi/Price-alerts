import json, os, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone

TOPIC = os.getenv("NTFY_TOPIC", "").strip()
FINNHUB = os.getenv("FINNHUB_API_KEY", "").strip()
CG = os.getenv("COINGECKO_API_KEY", "").strip()

def get(url, headers=None):
    h = {"User-Agent": "price-alerts", **(headers or {})}
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)

def notify(title, body):
    data = json.dumps({"topic": TOPIC, "title": title, "message": body, "priority": 4}).encode()
    req = urllib.request.Request("https://ntfy.sh/", data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30).close()

def fetch_prices(assets):
    prices, errors = {}, []
    ids = [a["symbol"] for a in assets if a["type"] == "crypto"]
    if ids:
        try:
            q = urllib.parse.urlencode({"ids": ",".join(ids), "vs_currencies": "usd"})
            d = get("https://api.coingecko.com/api/v3/simple/price?" + q, {"x-cg-demo-api-key": CG} if CG else {})
            for i in ids:
                if d.get(i, {}).get("usd"):
                    prices["crypto:" + i] = d[i]["usd"]
                else:
                    errors.append("No price for " + i)
        except Exception as e:
            errors.append(f"CoinGecko: {e}")
    for a in assets:
        if a["type"] != "stock":
            continue
        try:
            if not FINNHUB:
                raise ValueError("FINNHUB_API_KEY secret is missing")
            d = get("https://finnhub.io/api/v1/quote?symbol=" + urllib.parse.quote(a["symbol"]), {"X-Finnhub-Token": FINNHUB})
            if not d.get("c"):
                raise ValueError("no price returned")
            prices["stock:" + a["symbol"]] = d["c"]
            time.sleep(1.1)
        except Exception as e:
            errors.append(f"{a['symbol']}: {e}")
    return prices, errors

def evaluate(alerts, prices, old, send):
    new = {}
    for al in alerts:
        sig = f"{al['asset']}|{al['kind']}|{al['value']}"
        s = dict(old.get(al["id"], {}))
        if s.get("sig") != sig:
            s = {"sig": sig, "active": False}
        new[al["id"]] = s
        p = prices.get(al["asset"])
        if p is None:
            continue
        v, name = float(al["value"]), al["asset"].split(":")[1].upper()
        if al["kind"] == "drop":
            s["high"] = max(p, s.get("high", p))
            fall = (s["high"] - p) / s["high"] * 100
            hit, rearm = fall >= v, fall < v - min(0.5, v / 2)
            text = f"{name} is down {fall:.2f}% from its high of ${s['high']:,.8g}. Now ${p:,.8g}."
        elif al["kind"] == "below":
            hit, rearm = p < v, p > v * 1.005
            text = f"{name} is below ${v:,.8g}. Now ${p:,.8g}."
        else:
            hit, rearm = p > v, p < v * 0.995
            text = f"{name} is above ${v:,.8g}. Now ${p:,.8g}."
        if hit and not s["active"]:
            try:
                send(f"{name} price alert", text)
                s["active"] = True
            except Exception as e:
                print("Notification failed, will retry:", e)
        elif rearm:
            s["active"] = False
    return new

def main():
    if not TOPIC:
        sys.exit("Add the NTFY_TOPIC secret first.")
    if os.getenv("SEND_TEST") == "true":
        notify("Test alert", "Your price alerts can reach this iPhone.")
    with open("watchlist.json") as f:
        w = json.load(f)
    try:
        with open("state.json") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    prices, errors = fetch_prices(w["assets"])
    state = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "prices": prices, "errors": errors,
             "alerts": evaluate(w["alerts"], prices, old.get("alerts", {}), notify)}
    with open("state.json", "w") as f:
        json.dump(state, f, indent=1)
    print(f"{len(prices)} prices checked", *errors, sep="\n")
    if w["assets"] and not prices:
        sys.exit("No prices could be fetched.")

if __name__ == "__main__":
    main()
