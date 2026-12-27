"""Geographic helpers: distances and distance-to-route.

Coordinates are (latitude, longitude) in degrees. For the short distances
involved in a pickup detour, a local flat-earth projection around the route
is accurate enough and keeps the math easy to explain.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_RADIUS_KM = 6371.0


@dataclass(frozen=True)
class Place:
    name: str
    lat: float
    lon: float


def haversine_km(a: Place, b: Place) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a.lat, a.lon, b.lat, b.lon))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def _to_xy(place: Place, ref_lat: float) -> tuple[float, float]:
    """Project to local kilometres east/north of an arbitrary origin."""
    x = math.radians(place.lon) * EARTH_RADIUS_KM * math.cos(math.radians(ref_lat))
    y = math.radians(place.lat) * EARTH_RADIUS_KM
    return x, y


def _point_to_segment_km(
    point: tuple[float, float], start: tuple[float, float], end: tuple[float, float]
) -> tuple[float, float]:
    """Return (distance_km, fraction along segment of the closest point)."""
    px, py = point
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - sx, py - sy), 0.0
    fraction = max(0.0, min(1.0, ((px - sx) * dx + (py - sy) * dy) / length_sq))
    closest = (sx + fraction * dx, sy + fraction * dy)
    return math.hypot(px - closest[0], py - closest[1]), fraction


def distance_to_route_km(place: Place, route: list[Place]) -> tuple[float, float]:
    """Distance from *place* to a route polyline, and progress along it.

    Returns (distance_km, progress) where progress is 0 at the route start
    and 1 at the route end, measured by cumulative segment length. Progress
    lets us estimate when the driver will pass near the place.
    """
    if len(route) < 2:
        raise ValueError("a route needs at least two points")
    ref_lat = sum(p.lat for p in route) / len(route)
    point = _to_xy(place, ref_lat)
    points = [_to_xy(p, ref_lat) for p in route]
    segment_lengths = [
        math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])
    ]
    total = sum(segment_lengths) or 1.0

    best_distance = math.inf
    best_progress = 0.0
    travelled = 0.0
    for (start, end), length in zip(zip(points, points[1:]), segment_lengths):
        distance, fraction = _point_to_segment_km(point, start, end)
        if distance < best_distance:
            best_distance = distance
            best_progress = (travelled + fraction * length) / total
        travelled += length
    return best_distance, best_progress


def route_length_km(route: list[Place]) -> float:
    return sum(haversine_km(a, b) for a, b in zip(route, route[1:]))
