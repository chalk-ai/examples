"""Generate synthetic users, accounts and card transactions for the Chalk fraud tutorial.

Timestamps end at the moment you run this script, so time-windowed features
(last hour, last day) have data when you query them. The same seed always gives
the same users, amounts and fraud labels.

    uv run python generate_data.py            # writes data/users.csv, data/accounts.csv, data/transactions.csv
"""

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED = 29
NUM_USERS = 1_000
DAYS = 90
OUT = Path(__file__).parent / "data"

FIRST = ["Ada", "Grace", "Alan", "Katherine", "Linus", "Margaret", "Dennis", "Barbara", "Ken", "Frances",
         "Tim", "Radia", "John", "Hedy", "Edsger", "Annie", "Donald", "Joan", "Guido", "Sophie",
         "Niklaus", "Mary", "Vint", "Lynn", "Bjarne", "Shafi", "James", "Fei-Fei", "Leslie", "Jean"]
LAST = ["Lovelace", "Hopper", "Turing", "Johnson", "Torvalds", "Hamilton", "Ritchie", "Liskov", "Thompson",
        "Allen", "Berners-Lee", "Perlman", "McCarthy", "Lamarr", "Dijkstra", "Easley", "Knuth", "Clarke",
        "van Rossum", "Wilson", "Wirth", "Keller", "Cerf", "Conway", "Stroustrup", "Goldwasser", "Gosling",
        "Li", "Lamport", "Bartik"]

# (merchant, category, typical amount low, high)
EVERYDAY = [
    ("Blue Bottle Coffee", "food", 4, 12), ("Corner Deli", "food", 8, 25), ("Safeway", "grocery", 20, 160),
    ("Trader Joe's", "grocery", 15, 120), ("Shell", "fuel", 30, 80), ("Chevron", "fuel", 30, 85),
    ("Netflix", "subscription", 15, 23), ("Spotify", "subscription", 11, 17), ("Uber", "transport", 9, 45),
    ("Lyft", "transport", 9, 40), ("Walgreens", "pharmacy", 6, 60), ("Target", "retail", 15, 140),
    ("Amazon", "retail", 10, 180), ("Chipotle", "food", 11, 28), ("PG&E", "utilities", 60, 220),
]
LARGE_LEGIT = [("Delta Air Lines", "travel", 250, 1200), ("Hilton", "travel", 180, 900),
               ("IKEA", "home", 200, 1500), ("Kaiser Permanente", "medical", 150, 1100)]
TESTING_MERCHANTS = [("WebDonate", "charity", 0.5, 3), ("AppStore Mini", "digital", 0.99, 2.99),
                     ("ParkMeter Online", "parking", 1, 5)]
CASHOUT_MERCHANTS = [("GiftCardPlanet", "gift_cards", 300, 1000), ("ElectroMax", "electronics", 600, 2500),
                     ("CryptoSwap", "crypto", 500, 3000)]


def money(x: float) -> float:
    return round(x, 2)


def main() -> None:
    rng = random.Random(SEED)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = now - timedelta(days=DAYS)

    users, accounts, txns = [], [], []
    for uid in range(1, NUM_USERS + 1):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        name = f"{first} {last}"
        signup = start - timedelta(days=rng.randint(30, 1500))
        users.append({"id": uid, "name": name,
                      "email": f"{first.lower()}.{last.lower().replace(' ', '')}{uid}@example.com",
                      "signup_at": signup.isoformat()})
        # About 3% of accounts were opened by a fraudster with a stolen bank account in someone
        # else's name. They are recent, and every purchase on them is fraud.
        stolen = rng.random() < 0.03
        if stolen:
            title = f"{rng.choice(FIRST)} {rng.choice(LAST)}".upper()
            opened = start + (now - start) * rng.uniform(0.2, 0.9)
        else:
            title = name.upper()
            opened = signup + timedelta(days=rng.randint(0, 20))
        accounts.append({"id": uid, "user_id": uid, "title": title, "opened_at": opened.isoformat(),
                         "_stolen": stolen, "_opened": opened})

    tid = 0

    def add(account_id: int, merchant: str, category: str, amount: float, at: datetime, fraud: bool) -> None:
        nonlocal tid
        tid += 1
        txns.append({"id": tid, "account_id": account_id, "amount": money(amount), "merchant": merchant,
                     "category": category, "created_at": at.isoformat(), "is_fraud": fraud})

    for acct in accounts:
        aid = acct["id"]
        if acct["_stolen"]:
            # A few small purchases to look normal, then cash-out purchases. All fraud.
            t = acct["_opened"]
            for i in range(rng.randint(3, 9)):
                t += timedelta(hours=rng.uniform(2, 40))
                if t >= now:
                    break
                m, c, lo, hi = rng.choice(EVERYDAY[:6] if i < 2 else CASHOUT_MERCHANTS)
                add(aid, m, c, rng.uniform(lo, hi), t, True)
            continue
        # Some accounts spend far more than others, so a large amount is normal for them.
        spend_scale = rng.choice([0.5, 0.8, 1, 1, 1.5, 2.5, 4, 7])
        # Everyday spending: 0.3 to 1.6 purchases a day.
        per_day = rng.uniform(0.3, 1.6)
        t = start
        while True:
            t += timedelta(hours=rng.expovariate(per_day / 24))
            if t >= now:
                break
            m, c, lo, hi = rng.choice(EVERYDAY)
            add(aid, m, c, rng.uniform(lo, hi) * spend_scale, t, False)
        # A few legitimate large purchases, so "large amount" alone isn't enough.
        for _ in range(rng.choice([0, 0, 1, 1, 2])):
            m, c, lo, hi = rng.choice(LARGE_LEGIT)
            add(aid, m, c, rng.uniform(lo, hi) * max(spend_scale, 1), start + (now - start) * rng.random(), False)

    real_ids = [a["id"] for a in accounts if not a["_stolen"]]

    # Card testing: a burst of tiny charges, then a large cash-out purchase.
    for aid in rng.sample(real_ids, 45):
        t = start + (now - start) * rng.uniform(0.05, 0.999)
        for _ in range(rng.randint(5, 14)):
            t += timedelta(seconds=rng.randint(20, 240))
            m, c, lo, hi = rng.choice(TESTING_MERCHANTS)
            add(aid, m, c, rng.uniform(lo, hi), t, True)
        m, c, lo, hi = rng.choice(CASHOUT_MERCHANTS)
        add(aid, m, c, rng.uniform(lo, hi), t + timedelta(minutes=rng.randint(2, 30)), True)

    # Account takeover: one to three purchases far above the account's usual spend, within hours.
    for aid in rng.sample(real_ids, 45):
        t = start + (now - start) * rng.uniform(0.2, 0.999)
        for _ in range(rng.randint(1, 3)):
            t += timedelta(minutes=rng.randint(5, 180))
            m, c, lo, hi = rng.choice(CASHOUT_MERCHANTS)
            add(aid, m, c, rng.uniform(lo, hi), t, True)

    # Drop anything that landed in the future, then renumber in time order.
    txns = [x for x in txns if x["created_at"] <= now.isoformat()]
    txns.sort(key=lambda x: x["created_at"])
    for i, x in enumerate(txns, start=1):
        x["id"] = i

    OUT.mkdir(exist_ok=True)
    for name, rows in [("users", users), ("accounts", accounts), ("transactions", txns)]:
        rows = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
        with open(OUT / f"{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    fraud = sum(x["is_fraud"] for x in txns)
    print(f"Wrote {len(users)} users, {len(accounts)} accounts and {len(txns)} transactions "
          f"({fraud} fraud, {fraud / len(txns):.1%}) ending at {now.isoformat()}")


if __name__ == "__main__":
    main()
