import unittest

from meetmehere import CandidateStop, Place, plan_pickup_flexible, recommend_pickup
from meetmehere.geo import distance_to_route_km, haversine_km

ROUTE = [Place("A", 32.0, 34.8), Place("B", 32.5, 34.9), Place("C", 33.0, 35.0)]


class TestGeo(unittest.TestCase):
    def test_haversine_known_distance(self):
        tel_aviv = Place("Tel Aviv", 32.0853, 34.7818)
        haifa = Place("Haifa", 32.7940, 34.9896)
        self.assertAlmostEqual(haversine_km(tel_aviv, haifa), 81, delta=3)

    def test_point_on_route_has_small_distance(self):
        distance, progress = distance_to_route_km(Place("mid", 32.5, 34.9), ROUTE)
        self.assertLess(distance, 0.5)
        self.assertAlmostEqual(progress, 0.5, delta=0.05)


class TestRecommendPickup(unittest.TestCase):
    def test_on_route_stop_beats_far_stop(self):
        near = CandidateStop(Place("near", 32.5, 34.9), transit_minutes=30)
        far = CandidateStop(Place("far", 32.5, 35.3), transit_minutes=30)
        results = recommend_pickup(ROUTE, [far, near], 17 * 60, 16 * 60)
        self.assertEqual(results[0].stop.place.name, "near")

    def test_late_hitchhiker_is_infeasible(self):
        stop = CandidateStop(Place("start", 32.0, 34.8), transit_minutes=120)
        results = recommend_pickup(ROUTE, [stop], 17 * 60, 17 * 60)
        self.assertFalse(results[0].feasible)

    def test_detour_over_five_minutes_is_infeasible(self):
        far = CandidateStop(Place("far", 32.5, 35.3), transit_minutes=10)
        results = recommend_pickup(ROUTE, [far], 17 * 60, 16 * 60)
        self.assertGreater(results[0].driver_detour_minutes, 5)
        self.assertFalse(results[0].feasible)

    def test_explanation_mentions_detour_and_transit(self):
        stop = CandidateStop(Place("mid", 32.5, 34.9), transit_minutes=20)
        result = recommend_pickup(ROUTE, [stop], 17 * 60, 16 * 60)[0]
        self.assertIn("public transport", result.explain())
        self.assertIn("detour", result.explain())


class TestFlexiblePlan(unittest.TestCase):
    def test_leave_home_accounts_for_transit_and_buffer(self):
        stop = CandidateStop(Place("mid", 32.5, 34.9), transit_minutes=30)
        plan = plan_pickup_flexible(ROUTE, [stop], 17 * 60, buffer_minutes=10)[0]
        self.assertAlmostEqual(
            plan.leave_home_minute,
            plan.driver_arrival_minute - 40,
            places=6,
        )

    def test_detour_rule_still_applies(self):
        far = CandidateStop(Place("far", 32.5, 35.3), transit_minutes=10)
        plan = plan_pickup_flexible(ROUTE, [far], 17 * 60)[0]
        self.assertFalse(plan.feasible)


if __name__ == "__main__":
    unittest.main()
