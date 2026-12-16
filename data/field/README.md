# data/field — your own observations go here

These are the observer's own field records. Nothing in this folder is
simulated or reconstructed; every row is what was read and written down. The
triangulation figure (`figures/fig5_field_triangulation.png`) is drawn from
`observations.csv` once it has at least two bearings from two different
vantage points on the same evening.

| file | one row per | filled when |
|---|---|---|
| `vantage_points.csv` | planned or used observing spot | before the first evening (planned spots are pre-filled from public map data, see `docs/field-protocol.md`) |
| `observations.csv` | flock whose vanishing bearing you read | each evening, transcribed from the notebook |
| `roost_checks.csv` | walk-in check of the predicted area | the evening after a fix |
| `evenings.csv` | evening | each evening (weather, sunset, who observed) |

## `vantage_points.csv`

Five planned spots in public parks, taken from OpenStreetMap park polygons.
`bearing_true_to_city_hall` and `bearing_true_to_old_site` are computed
geodesic bearings (predictions under H1 and H0, see `docs/field-protocol.md`);
`bearing_mag_to_city_hall` and `bearing_mag_to_old_site` subtract the WMM2025
declination for Jan 1, 2027 (`declination_2027_deg`). Each point is a standing
spot chosen from satellite imagery: `imagery_view` is `open`, `partly open` or
`limited`, `imagery_checked` says which imagery and when, and `imagery_note`
says where to stand and what blocks the view. Satellite imagery does not show
the horizon from eye height, so `sightline_checked` records whether someone
stood there and confirmed the low view toward City Hall.

## `observations.csv`

| column | type | meaning |
|---|---|---|
| `obs_id` | text | e.g. `2027-01-09-V2-03` (date-vantage-sequence) |
| `date_local` | YYYY-MM-DD | Pacific local date |
| `time_local` | HH:MM | 24-h Pacific time the flock vanished from view |
| `vantage_id` | text | key into `vantage_points.csv` |
| `lat`, `lon` | decimal deg | where you actually stood (phone GPS), WGS84 |
| `gps_accuracy_m` | number | accuracy the phone reported |
| `bearing_mag_deg` | 0–359 | **magnetic** bearing exactly as read off the compass |
| `bearing_err_deg` | number | your honest ± (default 5; use 10 if the flock curved or you were rushed) |
| `compass` | text | `baseplate`, `sighting`, `phone` |
| `flock_size_class` | text | `1`, `2-5`, `6-20`, `21-50`, `51-200`, `>200` |
| `flock_size_est` | integer | best single number if you counted |
| `taxon_guess` | text | `amazona`, `parakeet`, `mixed`, `unknown` |
| `height` | text | `low` (< roofline), `mid`, `high` |
| `heading_stable` | y/n | did the flock hold one line until it vanished? |
| `notes` | text | anything else (wind, hawk, flock split …) |

The script converts `bearing_mag_deg` to true bearings with WMM2025 for the
exact place and date. Do **not** correct for declination in the field.

Privacy: record no faces, licence plates or house numbers. The red-crowned
amazon is listed as Endangered by the IUCN; keep exact roost coordinates out
of anything you make public (round to ~500 m).
