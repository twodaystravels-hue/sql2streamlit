"""Invented figures with the same columns as each query. One function per file in queries/."""
import numpy as np
import pandas as pd

THEMES = {"Ocean cruise": ["Norway in Spring", "Canaries Winter Sun", "Baltic Cities", "Northern Lights", "Mediterranean Classics", "British Isles", "Iceland Summer"],
          "River cruise": ["Danube Festive Markets", "Rhine Highlights", "Douro Valley", "Dutch Bulb Fields", "Moselle Wine", "Danube to the Black Sea"],
          "Escorted tours": ["India by Rail", "Moorish Spain", "Italian Lakes", "Croatian Islands", "Japan in Blossom", "Kenya Safari", "Egypt and the Nile"],
          "Hotel stays": ["Madeira Long Stay", "Costa Blanca Winter", "Malta Escape", "Cyprus Spring", "Gran Canaria Sun"]}


def rows(start_date=None):
    rng, out = np.random.default_rng(11), []
    months = pd.date_range("2024-02-01", periods=34, freq="MS")
    for p, (product, names) in enumerate(THEMES.items()):
        for k, name in enumerate(names):
            size, trend, start = rng.lognormal(4.1, .6), rng.normal(.008, .02), 0 if k % 4 else int(rng.integers(0, 28))
            cost = rng.uniform(55, 190)
            for channel, share, ctr in [("Email", .45, .021), ("Direct mail", .35, .006), ("Paid social", .2, .013)]:
                for kind, part in [("FTB", .3), ("STB", .2), ("RPT", .5)]:
                    for i, m in enumerate(months[start:], start):
                        season = 1 + .45 * np.cos(2 * np.pi * (m.month - 1.5 - p) / 12)
                        booked = rng.poisson(max(size * share * part * season * (1 + trend * i), .05))
                        sends = int(size * share * part * 900 * rng.normal(1, .05))
                        out.append((m, name, product, channel, kind, sends, int(sends * ctr * season * rng.normal(1, .08)), booked, round(size * share * part * cost * rng.normal(1, .05), 2)))
    out = pd.DataFrame(out, columns=["month", "campaign", "product", "channel", "customer_type", "sends", "clicks", "bookings", "spend"])
    return out if start_date is None else out[out["month"] >= pd.Timestamp(start_date)].reset_index(drop=True)
