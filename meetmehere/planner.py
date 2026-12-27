"""Pickup / drop-off recommendation.

The problem: a driver is travelling a known route. A hitchhiker starts
somewhere else and can reach candidate meeting points by public transport.
Which meeting point should they agree on?

A good meeting point balances three costs:
- the hitchhiker's public-transport time to reach it,
- the driver's detour to leave the route and come back,
- waiting time if one of them arrives much earlier than the other.

The same scoring works in reverse for a drop-off point: driver detour plus
the hitchhiker's onward public-transport time to their final destination.
"""

from __future__ import annotations

from dataclasses import dataclass

from .geo import Place, distance_to_route_km, route_length_km

# How many minutes of hitchhiker travel one kilometre of driver detour is
# "worth". Drivers are doing a favour, so their detour is penalised more
# than the same time spent by the hitchhiker on a bus.
DETOUR_MINUTES_PER_KM = 4.0
# A driver will not wait long at the roadside.
MAX_DRIVER_WAIT_MINUTES = 10.0
# May's rule of thumb: never ask a driver for more than a 5-minute detour.
MAX_DETOUR_MINUTES = 5.0


@dataclass(frozen=True)
class CandidateStop:
    place: Place
    # Public-transport minutes for the hitchhiker: to this stop for a
    # pickup, or from this stop to their destination for a drop-off.
    transit_minutes: float
    kind: str = "bus stop"  # e.g. interchange, gas station, train station


@dataclass(frozen=True)
class Recommendation:
    stop: CandidateStop
    score_minutes: float
    driver_detour_km: float
    driver_detour_minutes: float
    driver_arrival_minute: float  # minutes after midnight, estimate
    hitchhiker_arrival_minute: float
    feasible: bool

    def explain(self) -> str:
        wait = self.driver_arrival_minute - self.hitchhiker_arrival_minute
        wait_text = (
            f"you arrive {wait:.0f} min before the driver"
            if wait >= 0
            else f"the driver would wait {-wait:.0f} min"
        )
        return (
            f"{self.stop.place.name} ({self.stop.kind}): "
            f"{self.stop.transit_minutes:.0f} min by public transport, "
            f"driver detour ~{self.driver_detour_km:.1f} km "
            f"(~{self.driver_detour_minutes:.0f} min), {wait_text}"
        )


def recommend_pickup(
    driver_route: list[Place],
    candidates: list[CandidateStop],
    driver_departure_minute: float,
    hitchhiker_departure_minute: float,
    driver_speed_kmh: float = 80.0,
) -> list[Recommendation]:
    """Rank candidate pickup points, best first."""
    total_km = route_length_km(driver_route)
    drive_minutes = total_km / driver_speed_kmh * 60

    recommendations: list[Recommendation] = []
    for candidate in candidates:
        distance_km, progress = distance_to_route_km(candidate.place, driver_route)
        # Leaving the route and returning roughly doubles the off-route leg.
        detour_km = 2 * distance_km
        detour_minutes = detour_km / driver_speed_kmh * 60
        driver_arrival = driver_departure_minute + progress * drive_minutes
        hitchhiker_arrival = hitchhiker_departure_minute + candidate.transit_minutes
        driver_wait = max(0.0, hitchhiker_arrival - driver_arrival)
        hitchhiker_wait = max(0.0, driver_arrival - hitchhiker_arrival)

        score = (
            candidate.transit_minutes
            + DETOUR_MINUTES_PER_KM * detour_km
            + hitchhiker_wait
            + 2 * driver_wait  # making the driver wait is the worst outcome
        )
        recommendations.append(
            Recommendation(
                stop=candidate,
                score_minutes=score,
                driver_detour_km=detour_km,
                driver_detour_minutes=detour_minutes,
                driver_arrival_minute=driver_arrival,
                hitchhiker_arrival_minute=hitchhiker_arrival,
                feasible=(
                    driver_wait <= MAX_DRIVER_WAIT_MINUTES
                    and detour_minutes <= MAX_DETOUR_MINUTES
                ),
            )
        )

    # Feasible options first, then by score.
    return sorted(recommendations, key=lambda r: (not r.feasible, r.score_minutes))


def _clock(minute: float) -> str:
    minute = int(round(minute)) % (24 * 60)
    return f"{minute // 60:02d}:{minute % 60:02d}"


@dataclass(frozen=True)
class FlexiblePlan:
    """A pickup plan when the hitchhiker knows about the ride hours ahead.

    With enough notice, departure time is a choice, not a constraint. The
    right objective is then total door-to-door time: public transport to the
    stop, a safety buffer, and the remaining ride with the driver. Later
    pickup points shorten the ride but lengthen the transit leg, so the
    optimum is usually somewhere in the middle of the route.
    """

    stop: CandidateStop
    leave_home_minute: float
    driver_arrival_minute: float
    destination_arrival_minute: float
    total_minutes: float
    driver_detour_minutes: float
    feasible: bool

    def explain(self) -> str:
        return (
            f"{self.stop.place.name} ({self.stop.kind}): "
            f"leave home {_clock(self.leave_home_minute)}, "
            f"{self.stop.transit_minutes:.0f} min by public transport, "
            f"driver detour ~{self.driver_detour_minutes:.0f} min, "
            f"arrive {_clock(self.destination_arrival_minute)} "
            f"(total {self.total_minutes:.0f} min)"
        )


def plan_pickup_flexible(
    driver_route: list[Place],
    candidates: list[CandidateStop],
    driver_departure_minute: float,
    driver_speed_kmh: float = 60.0,
    buffer_minutes: float = 10.0,
) -> list[FlexiblePlan]:
    """Rank pickup points assuming the hitchhiker can leave when advised."""
    total_km = route_length_km(driver_route)
    drive_minutes = total_km / driver_speed_kmh * 60
    destination_arrival = driver_departure_minute + drive_minutes

    plans: list[FlexiblePlan] = []
    for candidate in candidates:
        distance_km, progress = distance_to_route_km(candidate.place, driver_route)
        detour_minutes = 2 * distance_km / driver_speed_kmh * 60
        driver_arrival = driver_departure_minute + progress * drive_minutes
        leave_home = driver_arrival - buffer_minutes - candidate.transit_minutes
        total = destination_arrival - leave_home
        plans.append(
            FlexiblePlan(
                stop=candidate,
                leave_home_minute=leave_home,
                driver_arrival_minute=driver_arrival,
                destination_arrival_minute=destination_arrival,
                total_minutes=total,
                driver_detour_minutes=detour_minutes,
                feasible=detour_minutes <= MAX_DETOUR_MINUTES,
            )
        )
    return sorted(plans, key=lambda p: (not p.feasible, p.total_minutes))
