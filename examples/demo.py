"""Demo scenario with sample data.

Driver: Tel Aviv -> Haifa, leaving 17:00.
Hitchhiker: in Netanya, can leave at 16:40, wants to join the ride north.
Transit times below are illustrative sample values, not live schedules.
"""

from meetmehere import CandidateStop, Place, recommend_pickup

DRIVER_ROUTE = [
    Place("Tel Aviv", 32.0853, 34.7818),
    Place("Herzliya", 32.1624, 34.8447),
    Place("Netanya", 32.3215, 34.8532),
    Place("Hadera", 32.4340, 34.9197),
    Place("Zichron Yaakov", 32.5730, 34.9530),
    Place("Atlit", 32.6900, 34.9400),
    Place("Haifa", 32.7940, 34.9896),
]

CANDIDATES = [
    CandidateStop(Place("Netanya Interchange", 32.3130, 34.8730), 12, "interchange"),
    CandidateStop(Place("Beit Yanai Junction", 32.3830, 34.8710), 25, "bus stop"),
    CandidateStop(Place("Hadera Interchange", 32.4450, 34.9170), 40, "interchange"),
    CandidateStop(Place("Zichron Yaakov Junction", 32.5700, 34.9600), 65, "bus stop"),
]

if __name__ == "__main__":
    results = recommend_pickup(
        driver_route=DRIVER_ROUTE,
        candidates=CANDIDATES,
        driver_departure_minute=17 * 60,
        hitchhiker_departure_minute=16 * 60 + 40,
    )
    for rank, result in enumerate(results, start=1):
        status = "" if result.feasible else "  [driver would wait too long]"
        print(f"{rank}. {result.explain()}{status}")
