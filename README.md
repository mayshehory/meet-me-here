# MeetMeHere

**Where should the driver stop for you?**

▶ **Live demo:** https://mayshehory.github.io/meet-me-here/

Hitchhiking has an awkward coordination problem: the driver knows their
route, the hitchhiker knows where they are, and neither knows the best
place to meet. MeetMeHere computes it.

Given the driver's route, the hitchhiker's starting point and the shared
destination, MeetMeHere ranks candidate meeting points (interchanges, bus
stops, train stations) and answers three questions:

1. **Where** should they meet?
2. **When** should the hitchhiker leave home?
3. **Who waits** — and for how long?

## Key design decisions

These came from actually hitchhiking, not from theory:

- **The driver's detour is a hard constraint, not a soft cost.** Asking a
  driver for more than ~5 minutes of detour is unreasonable, so candidate
  stops beyond that are rejected outright, however good they are for the
  hitchhiker. The limit is adjustable in the UI.
- **The driver should not wait at the roadside.** Waiting is pushed to the
  hitchhiker, who waits at a station instead.
- **A safety buffer absorbs transit delays.** The plan aims to get the
  hitchhiker to the meeting point a few minutes before the driver passes,
  so one late bus does not cost the ride. The buffer is a deliberate
  trade-off: less risk of missing the ride, more time waiting at the stop.
- **Knowing about the ride hours ahead changes the optimum.** When the
  departure time is flexible, the best meeting point shifts farther along
  the driver's route: the hitchhiker spends more time on public transport
  so that less of the trip depends on the ride. MeetMeHere therefore
  optimizes total door-to-door time, not just the meeting point.
- **Three time modes**, like a transit app: leave now (the system decides
  who leaves immediately and who can leave later), driver departure time,
  or arrive-by time.
- **The driver's destination is optional.** Usually it is the same as the
  hitchhiker's, so the form defaults to that instead of demanding it.

## How it works

1. The driver's route is a polyline of waypoints. For each candidate stop,
   the detour is estimated from the stop's distance to the route.
2. Candidates that violate the detour limit are discarded.
3. For the remaining candidates, real public-transport itineraries from the
   hitchhiker to the stop are fetched from the
   [Transitous](https://transitous.org/) / MOTIS routing API, which routes
   over the Israel Ministry of Transport GTFS feed. If the fetch fails, the
   UI falls back to an estimate and labels it as one.
4. Each candidate is scored on total door-to-door time plus a penalty for
   driver detour, and the top three are shown on a map with a ready-to-send
   message for the driver ("Meet me at Bnei Brak station at 17:25 — it's on
   your way").

The core scoring logic also exists as a small, dependency-free Python
package (`meetmehere/`) with unit tests, so the algorithm can be read and
tested without the UI.

## Run it

Web UI: open `index.html` in a browser, or use the live demo above.

Python demo and tests:

```bash
PYTHONPATH=. python examples/demo.py
python -m unittest discover -s tests -v
```

## Honest limitations

- Candidate stops are currently a hand-written list for the Tel Aviv area,
  and driver routes are waypoint approximations, not real routed paths.
  Detours are therefore estimates.
- Transit times are real (GTFS-based), but the driver's travel time along
  the route is estimated from distance, without traffic.
- Extracting the driver's route automatically from a Waze / Google Maps
  screenshot is planned; today the screenshot can be attached for reference
  and the origin/destination are confirmed manually.

## Roadmap

1. Real candidate stops from OpenStreetMap / Israel GTFS along the route.
2. Real driver routing (e.g. OSRM) for true detour calculation.
3. Route extraction from a screenshot the driver sends.
4. Drop-off planning: the symmetric problem of where to get out.
5. Safety: only public, well-lit stopping places; trip sharing with a
   trusted contact.

## Built by

May Shehory — B.Sc. Computer Science, Afeka College of Engineering.
