"""Three driver origins for the same trip: Kikar Hamedina -> Camp Nachshonim.

Assumed driver routes (sample): Ra'anana via Route 6, Rishon LeZion via
Route 431, Ramat Gan via Route 5. Transit times from Kikar Hamedina are
illustrative sample values, not live schedules.
"""

from meetmehere import CandidateStop, Place, recommend_pickup

NACHSHONIM = Place("Camp Nachshonim", 32.0560, 34.9670)

# Public-transport minutes from Kikar Hamedina, Tel Aviv (sample values).
CANDIDATES = [
    CandidateStop(Place("Savidor Central station", 32.0835, 34.7980), 12, "train station"),
    CandidateStop(Place("HaShalom station", 32.0730, 34.7930), 18, "train station"),
    CandidateStop(Place("Bnei Brak station", 32.0860, 34.8330), 25, "train station"),
    CandidateStop(Place("Morasha Interchange", 32.1180, 34.8390), 35, "interchange"),
    CandidateStop(Place("Kiryat Aryeh station", 32.1110, 34.8630), 38, "train station"),
    CandidateStop(Place("Ra'anana West station", 32.1840, 34.8740), 50, "train station"),
    CandidateStop(Place("Kfar Saba Nordau station", 32.1700, 34.9180), 55, "train station"),
    CandidateStop(Place("Rosh HaAyin North station", 32.1130, 34.9360), 55, "train station"),
    CandidateStop(Place("Ben Gurion Airport station", 32.0000, 34.8700), 30, "train station"),
    CandidateStop(Place("Lod station", 31.9450, 34.8830), 35, "train station"),
    CandidateStop(Place("Shoham Interchange", 31.9980, 34.9450), 65, "interchange"),
]

SCENARIOS = {
    "Driver from Ra'anana (via Route 6)": [
        Place("Ra'anana", 32.1840, 34.8710),
        Place("Kfar Saba", 32.1750, 34.9070),
        Place("Jaljulia Interchange", 32.1480, 34.9360),
        Place("Kessem Interchange", 32.0960, 34.9230),
        Place("Rosh HaAyin South", 32.0700, 34.9500),
        NACHSHONIM,
    ],
    "Driver from Rishon LeZion (via Route 431)": [
        Place("Rishon LeZion", 31.9730, 34.7920),
        Place("Ben Gurion area", 32.0000, 34.8700),
        Place("Shoham Interchange", 31.9980, 34.9450),
        Place("Elad", 32.0500, 34.9500),
        NACHSHONIM,
    ],
    "Driver from Ramat Gan (via Route 5)": [
        Place("Ramat Gan", 32.0680, 34.8240),
        Place("Bnei Brak", 32.0860, 34.8330),
        Place("Morasha Interchange", 32.1180, 34.8390),
        Place("Kessem Interchange", 32.0960, 34.9230),
        Place("Rosh HaAyin South", 32.0700, 34.9500),
        NACHSHONIM,
    ],
}

if __name__ == "__main__":
    for name, route in SCENARIOS.items():
        print(f"\n{name}:")
        results = recommend_pickup(
            driver_route=route,
            candidates=CANDIDATES,
            driver_departure_minute=17 * 60 + 30,
            hitchhiker_departure_minute=17 * 60,
            driver_speed_kmh=60.0,
        )
        feasible = [r for r in results if r.feasible][:3]
        for rank, result in enumerate(feasible, start=1):
            print(f"  {rank}. {result.explain()}")
