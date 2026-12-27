"""May's real scenario, with illustrative sample transit times.

Hitchhiker: Kikar Hamedina, Tel Aviv -> Camp Nachshonim.
Driver (assumed): Tel Aviv -> Nachshonim via Route 5 and Route 444,
leaving 30 minutes after the hitchhiker can leave.

Transit times are sample values to demonstrate the algorithm; the real
version will query live public-transport directions.
"""

from meetmehere import CandidateStop, Place, recommend_pickup

DRIVER_ROUTE = [
    Place("Tel Aviv centre", 32.0853, 34.7818),
    Place("Savidor Central", 32.0835, 34.7980),
    Place("Morasha Interchange", 32.1180, 34.8390),
    Place("Kessem Interchange", 32.0960, 34.9230),
    Place("Rosh HaAyin South", 32.0700, 34.9500),
    Place("Camp Nachshonim", 32.0560, 34.9670),
]

# Public-transport minutes from Kikar Hamedina, Tel Aviv (sample values).
CANDIDATES = [
    CandidateStop(Place("Savidor Central station", 32.0835, 34.7980), 12, "train station"),
    CandidateStop(Place("Bnei Brak station", 32.0860, 34.8330), 25, "train station"),
    CandidateStop(Place("Morasha Interchange", 32.1180, 34.8390), 35, "interchange"),
    CandidateStop(Place("Kiryat Aryeh station, Petah Tikva", 32.1110, 34.8630), 38, "train station"),
    CandidateStop(Place("Rosh HaAyin North station", 32.1130, 34.9360), 55, "train station"),
]

if __name__ == "__main__":
    results = recommend_pickup(
        driver_route=DRIVER_ROUTE,
        candidates=CANDIDATES,
        driver_departure_minute=17 * 60 + 30,
        hitchhiker_departure_minute=17 * 60,
        driver_speed_kmh=60.0,
    )
    print("Pickup options, Kikar Hamedina -> Camp Nachshonim (max 5 min driver detour):")
    for rank, result in enumerate(results, start=1):
        status = "" if result.feasible else "  [not feasible]"
        print(f"{rank}. {result.explain()}{status}")
