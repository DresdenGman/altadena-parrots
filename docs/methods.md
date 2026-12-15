# Methods

## 1. Data retrieval

`scripts/fetch_*.py`, run by `.github/workflows/fetch-data.yml` on December
15, 2026. Every file is logged in `data/raw/MANIFEST.json` with URL, licence,
UTC retrieval time, byte size and SHA-256.

- **eBird via GBIF.** Occurrence search for order Psittaciformes
  (`orderKey=1445`) in the box 34.08–34.24° N, 118.22–118.02° W, paged by
  year. Records from the eBird Observation Dataset
  (`4fa7b334-ce0d-4e88-aaae-2e0c138d049e`) with `occurrenceStatus` PRESENT or
  DETECTED are used. GBIF's eBird copy ends December 31, 2025.
- **iNaturalist.** API v1, taxon Psittaciformes (18874), same box. Captive
  and obscured records are dropped, as are records with positional accuracy
  worse than 1,000 m. Only id, time, place, taxon and licence are stored.
- **Effort.** Counts of all bird records (class Aves) per 0.01° × 0.012° cell
  (about 1.1 km) for two periods: Jan 8, 2022 – Jan 7, 2025 and Jan 8, 2025 –
  Dec 14, 2026, from both APIs (`limit=0` / `per_page=0`).
- **Fire perimeter.** CAL FIRE FRAP feature service, `FIRE_NAME='EATON'`,
  `YEAR_=2025`.
- **Basemap.** TIGER/Line 2024 places; OpenStreetMap roads, parks and named
  landmarks through Overpass.

## 2. Dusk gatherings

Sunset is computed for each record's date and place with `astral` (positions
rounded to 0.01°, which changes sunset by under 3 s). A *dusk gathering* is an
eBird checklist reporting ≥ 100 *Amazona* that started between 120 minutes
before and 45 minutes after sunset. eBird gives only the start time, so the
window is wide on purpose.

Sites are DBSCAN clusters on haversine distance (ε = 350 m, at least 4
checklists) and are named after the nearest OpenStreetMap park or landmark,
with the distance kept in `roost_clusters.csv`.

The roost season runs September to March and is named by its autumn year
(2024-25).

## 3. Did the old site stop?

- **Share test.** Within September to December only (because of the eBird
  end date), the share of site-evenings with a dusk gathering that fall at the
  old site in the 2016-17 to 2023-24 seasons is the null rate; a one-sided
  binomial test asks whether 0 of 80 in 2025 is lower.
- **Effort check.** In the old site's cell, the rate of dusk gatherings per
  eBird bird record in the three years before the fire, times the number of
  bird records after, gives the expected count; a Poisson test compares it
  with the observed count.

## 4. Reporting rates

For each cell and period, *Amazona* records ÷ all bird records. Cells are
"burned" when at least half of their area is inside the perimeter and "unburned" when none of it is; partly burned cells are left out of the comparison. Pooled
rates come with 95 % intervals from 4,000 bootstrap resamples of cells.
Cells with fewer than 50 bird records in either period are left blank on the
map. iNaturalist rates are reported but not relied on, because one survey at
City Hall dominates its 2025–26 parrot records.

## 5. Triangulation

`src/altadena_parrots/declination.py` converts magnetic to true bearings with
WMM2025 at the observer's position and date (11.32° E at Pasadena City Hall
on December 15, 2026; the high-resolution model gives 11.26°).

`src/altadena_parrots/triangulate.py` works in an azimuthal-equidistant
projection centred on the study area, with geodesic bearings from `pyproj`:

- pairwise ray crossings, forward of both observers;
- a weighted least-squares fix (weights 1/σ²) with a covariance from the
  angular errors converted to metres at each observer's range, rejecting sets
  whose bearings are within 2° of parallel;
- a count of overlapping ±σ wedges on a 25 m grid;
- a likelihood surface in which each bearing error follows a von Mises
  distribution (κ = 1/σ²) mixed with a 10 % uniform outlier term, and the
  50 % and 90 % highest-density regions as polygons.

The tests in `tests/` use clearly labelled synthetic cases only: known
targets, symmetric layouts, parallel bearings and an outlier.
