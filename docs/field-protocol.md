# Field protocol: sunset compass triangulation of the Pasadena parrot roost

This is the protocol I followed in the field: when to go, how to read a
compass, and how the readings went into `data/field/observations.csv`.

## What the field work should answer

The public records (see the README) say the big dusk gathering moved from
La Pintoresca Park on Fair Oaks Ave to Pasadena City Hall, 2.5 km to the
south-southeast, after January 2025. Counts from birders only say where people
stood and counted. They do not say where the flocks come from or where they
finally settle. Compass bearings taken at dusk from several spots can test
three ideas:

| hypothesis | what you would see |
|---|---|
| **H1** City Hall is the roost | bearings from every vantage point converge on City Hall |
| **H0** birds still go to the old site | bearings converge near La Pintoresca Park |
| **H2** City Hall is a staging point | flocks gather at City Hall, then leave together on a common heading after sunset |

`figures/fig4_field_plan.png` shows the bearing you would read from each
vantage point under H1 and H0. Those lines are predictions.

## When

- Roost season, **September to March**. Flocks are scattered in the breeding
  season (April to August); stay away from nest trees then.
- **4 to 6 evenings**, spread over at least 3 weeks, so one odd evening can't
  dominate.
- Clear or lightly overcast evenings with little wind. Skip rain and Santa Ana
  wind days; flocks fly low and erratically.
- Arrive 60 minutes before sunset. Record from **45 minutes before sunset to
  civil dusk**. Most eBird checklists at City Hall in 2025 started around
  23 minutes before sunset (half of them between 42 and 13 minutes before).

| date | sunset | civil dusk |
|---|---|---|
| Oct 1 | 18:36 | 19:01 |
| Nov 15 | 16:48 | 17:15 |
| Dec 21 | 16:46 | 17:15 |
| Jan 1 | 16:53 | 17:22 |
| Feb 1 | 17:22 | 17:49 |
| Mar 1 | 17:48 | 18:14 |

(Pasadena City Hall, Pacific time, computed with `astral`. Daylight saving
time ends on the first Sunday of November and starts on the second Sunday of
March.)

## Where

Five public parks, 1.8 to 2.4 km from City Hall, chosen from OpenStreetMap so
that the lines of sight cross at wide angles. Standing spots, coordinates and
the expected bearings are in `data/field/vantage_points.csv`.

| id | park | stand | true to City Hall | magnetic under H1 | magnetic under H0 | H1 vs H0 | view in satellite imagery |
|---|---|---|---|---|---|---|---|
| V1 | Washington Park | open lawn, east part | 197° | 186° | 267° | 81° | partly open: mature trees and houses block the low view SSW |
| V2 | Jefferson Park | east side of the ballfield | 252° | 240° | 288° | 47° | open across the ballfield; I-210 250 m south |
| V3 | Allendale Park | south side, by Allendale Rd | 3° | 352° | 343° | 9° | open across the ballfield to the north |
| V4 | Singer Park | small lawn south of W California Blvd | 40° | 29° | 357° | 32° | limited: ringed by trees, apartments just west; sky overhead only |
| V5 | Brookside Park | east side of the ballfields | 109° | 97° | 26° | 72° | partly open: the wooded east bank of the Arroyo rises about 40 m within 200 m toward City Hall |

V1, V5 and V2 separate H1 from H0 best. V3 cannot tell them apart (both
targets lie almost due north) but it fixes the range along the north-south
line. At V5, flocks heading for City Hall vanish over the ridge early: record
the bearing where they cross the ridge line.

The "view" column comes from Google Maps satellite imagery (Airbus, Maxar,
Vexcel) checked on 2026-12-15. Satellite imagery shows trees and buildings
around each spot but not what the horizon looks like from eye height, so on
the first visit to each park confirm the low view toward City Hall, move the
spot if it is blocked, update its coordinates, and set `sightline_checked`
to `y`.

Check the posted park hours before each visit. Stay on public sidewalks and
park paths.

## Kit

- A baseplate or sighting compass (a phone compass drifts near cars and steel)
- Phone for GPS position and time
- Pencil notebook, binoculars, a headlamp for the walk back

## Reading a bearing

1. Stand at least 5 m from cars, steel poles, fences and transformers. Keep
   the phone, keys and binoculars away from the compass while you read it.
2. Pick a flock flying with a steady heading, not circling.
3. Follow it until it drops below the skyline or you lose it. Sight along the
   compass at the point where it vanished.
4. Write down the **magnetic** bearing to the nearest degree, the time, the
   flock size class, height (`low`, `mid`, `high`) and whether the heading
   held steady.
5. Do **not** correct for declination in the field. The script does it with
   the World Magnetic Model (WMM2025), which gives about **11.3° E** at City
   Hall for 2026 and 2027: true = magnetic + 11.3°.
6. Use `bearing_err_deg = 5` for a clean reading and `10` if the flock curved
   or you were rushed.

Before the first flock each evening, if the City Hall dome is visible from
your spot, take a bearing on it: it should be close to the "magnetic under
H1" value above. If it is off by more than 5°, look for steel nearby before
going on.

## Observers

A fix needs bearings from **at least two vantage points on the same evening**.
Two or three people at different parks give the strongest result. A single
observer can cover one park per evening (V2, V5, V1, V3, V4 in turn) and pool
the evenings with `python scripts/field_triangulation.py --pool`. That
assumes the roost did not move between those evenings, and the figure and
`field_fixes.csv` say when a result is pooled.

A printable kit for the evenings from 2026-12-15 to 2026-12-28 is in
`docs/field-kit/`: `field-kit.pdf` (one page of times, spots and how to read
a bearing, plus a blank log page) and `phone-log.pdf` (a fillable form for a
phone). Make a kit for other dates with
`python scripts/make_field_sheet.py 2027-01-05 14`.

## After an evening

1. Copy the notebook into `data/field/observations.csv` and
   `data/field/evenings.csv` (schemas in `data/field/README.md`).
2. Run `python scripts/field_triangulation.py`. With bearings from two or
   more vantage points on one evening it writes
   `data/processed/field_fixes.csv` and `figures/fig5_field_triangulation.png`
   with ±error wedges, the least-squares fix and the 50 % and 90 % highest
   density regions.
3. The next evening, walk the public streets inside the 90 % region at dusk
   and record what you find in `data/field/roost_checks.csv`.

## Care for the birds and for people

- The red-crowned amazon is listed as Endangered by the IUCN. Do not publish
  the exact roost tree; round public coordinates to about 500 m.
- No playback, no flash, no climbing, no entering private yards.
- Do not photograph people, house numbers or licence plates.
- Counts are useful to others: an eBird checklist for each evening adds to
  the public record this analysis was built from.
