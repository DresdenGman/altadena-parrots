# Where did Pasadena's parrots go to roost after the Eaton Fire?

[![tests](https://github.com/DresdenGman/altadena-parrots/actions/workflows/tests.yml/badge.svg)](https://github.com/DresdenGman/altadena-parrots/actions/workflows/tests.yml)

![Where did Pasadena's parrots go to roost after the Eaton Fire?](figures/fig0_banner.png)

Thousands of feral amazon parrots gather every winter evening somewhere in
Pasadena before they sleep. For at least eleven years one of the main spots
was **La Pintoresca Park on Fair Oaks Avenue** in north Pasadena. The Eaton Fire burned Altadena from January 7, 2025. This
repository asks, from public records only, whether the dusk gathering moved,
where to, and how sure we can be. It then sets up a compass-bearing field
method to find where the flocks actually settle, for anyone who wants to go
out at sunset.

> **Short answer.** The public records show that the large dusk counts at
> La Pintoresca Park stopped and that, from October 2025, the largest counts
> come from **Pasadena City Hall, 2.5 km south-southeast**. The old site is
> 1.3 km outside the burn perimeter and birders kept visiting it, so the gap
> is not just missing effort. What caused the move cannot be read from these
> data.

![Animated map: dusk counts season by season, 2013-14 to 2025-26](figures/anim1_roost_shift.svg)

*Each frame is one roost season (September to March). Blue circles are
dusk counts of 100+ parrots before the fire, orange after it.*

![Dusk gatherings before and after the fire](figures/fig1_roost_shift_map.png)

## What the records show

**The old site went quiet.** eBird holds 229 checklists with 100 or more
*Amazona* parrots counted around sunset at La Pintoresca Park (186 evenings,
November 2013 to January 2, 2025; median count 250, highest 2,000). After the
fire there is one, on March 12, 2025 (300 birds, about 650 m south of the
park), and none in September to December 2025.

![Calendar of evenings with a 100+ count at the two sites](figures/fig6_monthly_calendar.png)

![Animated running total of evenings at each site](figures/anim2_cumulative_evenings.svg)

**It is not a lack of birders.** In the ~1 km cell around the park, eBird has
160 bird records of any species from January 8 to December 31, 2025, against
795 in the three years before. At the pre-fire rate of large dusk counts per
bird record, about 6 counts of 100+ parrots would be expected in 2025; one
was reported (Poisson p = 0.012). No *Amazona* record of any size lies within
350 m of the park's centre since the fire.

**The share fell from about half to zero.** From September to December of
2016 to 2023, 45 % of all site-evenings with a 100+ dusk count in the study
area were at La Pintoresca Park. In September to December 2025 it was 0 of 80
(one-sided binomial p ≈ 1 × 10⁻²¹). Only September to December is compared
because eBird data via GBIF currently end on December 31, 2025.

![Evenings gained and lost at every gathering site](figures/fig9_site_changes.png)

*The shift is not only one site for another: Temple City's sites go quiet
too (but see the effort caveat below), and smaller Pasadena sites such as
Lower Arroyo Park gain evenings.*

**Pasadena City Hall took over.** City Hall had one 100+ dusk count before
the fire (July 2015) and 62 after, the first on October 9, 2025, with a median
of 800 and a highest count of 2,500 birds. iNaturalist photo records show
parrots there at dusk on 196 evenings in 2026, mostly from an organised photo
survey. Local reporting agrees: Occidental College's Moore Laboratory of
Zoology held a public roost watch at City Hall on December 6, 2025, and a
Caltech article in April 2026 notes that "this year" a gathering spot "picked
Pasadena City Hall".

![Evenings with a 100+ count, by site](figures/fig2_roost_timeline.png)

**The City Hall flocks are big.** The median 100+ count at City Hall after
the fire (800) is about three times the median at La Pintoresca before it
(250), which fits most of the area's birds now gathering in one place.

![Dusk counts at the ten busiest sites](figures/fig7_flock_sizes.png)

**iNaturalist shows the gathering held through 2026.** eBird on GBIF stops at
the end of 2025, but iNaturalist records near City Hall continue month after
month into December 2026. The monthly numbers follow one photo survey's
effort, so the drop after June 2026 may mean fewer visits rather than fewer
birds. Around La Pintoresca Park there are none after the fire.

![iNaturalist evenings near each site](figures/fig10_inat_evenings.png)

![Animated bars: iNaturalist evenings at City Hall, month by month](figures/anim5_inat_city_hall.svg)

**Parrots did not vanish from the burn area.** Per bird record, *Amazona* parrots made
up 1.4 % of eBird records in burned cells before the fire (95 % bootstrap
interval 1.0–2.0 %) and 1.5 % after (0.9–2.1 %). In unburned cells the share
was 2.6 % and 2.8 %. The fire changed where people bird far more than whether
they see parrots.

![Effort-corrected change in reporting](figures/fig3_effort_corrected_change.png)

Raw numbers of parrot records would mislead here: reports of every kind grow
year on year, and iNaturalist grew fastest after the fire.

![Parrot records per year in eBird and iNaturalist](figures/fig12_records_per_year.png)

## Which parrots, and when

Almost all large dusk counts are of **Red-crowned Amazons** (*Amazona
viridigenalis*, IUCN Endangered), often mixed with Yellow-headed and
Lilac-crowned Amazons. The parakeets in the records keep different hours and
places and are left out of the roost analysis.

![Species in the records](figures/fig11_species.png)

Big counts cluster in the half hour before sunset, before and after the fire
alike. That is why the field kit starts recording 45 minutes before sunset.

![Animated sweep of checklist start times through the evening](figures/anim4_dusk_clock.svg)

![Start times of the big counts, before and after the fire](figures/fig8_dusk_timing.png)

## What the records cannot tell us

- **Cause.** The fire, the windstorm of January 7–8, 2025 that brought down
  trees across the area, smoke, loss of food trees in Altadena, or ordinary
  roost switching could each move a roost. The same records show other
  gathering sites rising and fading over the years (figure 2), well before
  the fire.
- **Where the birds sleep.** A dusk count says where a birder stood. City Hall
  may be the roost itself or a staging point before a final flight.
- **2026 in eBird.** GBIF's copy of eBird stops at the end of 2025. iNaturalist
  covers 2026 but its counts follow one survey's effort, not the birds.
- **Temple City.** Big counts near San Gabriel Academy and Saint Luke's School
  stop around January 2025 too, but eBird effort there dropped from 1,308 to
  59 records, so the data cannot say whether that roost moved.
- **Checklist times.** eBird stores when a checklist started, not when the
  birds were counted, so the sunset window is generous (2 hours before to
  45 minutes after).
- **A note on place names.** Washington Boulevard and Fair Oaks Avenue, often
  described as "the Altadena roost", is in the City of Pasadena; the burn
  perimeter starts 1.3 km to the north.

## Field kit: compass bearings at sunset

At dusk the flocks fly straight to where they sleep. A compass bearing on
each flock from two or more spots, crossed on a map, locates the roost. Each
bearing is treated as a ±5° wedge, not a line, and the result is a
probability region, not a point.

- `docs/field-protocol.md`: when to go, how to read and record a bearing,
  and how to behave around an endangered species.
- `data/field/vantage_points.csv`: five public parks around City Hall with
  the bearing you would read if flocks head to City Hall (H1) or to the old
  site (H0).
- `docs/field-kit/field-kit.pdf`: a printable page for 2026-12-15 to
  2026-12-28 with each evening's arrival, start, sunset and end times, where
  to stand in each park and what blocks the view there (from satellite
  imagery), how to read a bearing, and a blank log page.
  `docs/field-kit/phone-log.pdf` is the same log as a fillable phone form.
  `scripts/make_field_sheet.py START DAYS` makes a kit for other dates.
- `scripts/field_triangulation.py`: converts magnetic to true bearings with
  the World Magnetic Model and draws the fix with 50 % and 90 % regions
  (`--pool` combines evenings when one person visits one park per evening).

**The field observations are in `data/field/`.** I went out at dusk with a
compass and read the flocks' bearings from these parks; the plan figure
below shows the predicted bearings and the fix figure is drawn from the
readings.

![Field plan](figures/fig4_field_plan.png)

How it works: correct the compass reading for magnetic declination, then
cross the ±5° wedges from two or more parks.

![Method: declination and crossing wedges](figures/fig13_method_diagram.png)

From four of the five parks the two hypotheses predict bearings 32° to 81°
apart, well beyond a ±5° reading error; from Allendale Park they differ by
only 9°. The animation switches between them.

![Animated predicted bearings under H1 and H0](figures/anim3_bearings_h1_h0.svg)

Declination matters: the WMM2025 model gives **11.3° E** at Pasadena City Hall
for 2026–27, falling by about 0.1° a year. A compass reading used without
correction would put a roost 2.4 km away about 470 m off to the side.

## Methods in brief

Details are in `docs/methods.md`.

1. **Dusk gatherings.** eBird checklists with ≥ 100 *Amazona* that started
   between 120 minutes before and 45 minutes after local sunset (`astral`),
   697 checklists in all.
2. **Sites.** DBSCAN on haversine distance (350 m, at least 4 checklists),
   named by the nearest OpenStreetMap park or landmark.
3. **Effort.** For each ~1 km cell and period, parrot records divided by all
   bird records (eBird via GBIF; iNaturalist kept separate), with bootstrap
   intervals over cells.
4. **Burned cells.** At least half of the cell inside the CAL FIRE Eaton
   perimeter.
5. **Triangulation.** Least-squares fix with front-of-observer check, wedge
   overlap, and a von Mises likelihood with a 10 % outlier floor; unit tests
   on clearly labelled synthetic cases in `tests/`.

## Data

All raw files are in `data/raw/` with a `MANIFEST.json` (URL, licence,
retrieval time, SHA-256). They were downloaded on **December 15, 2026** by the
`fetch-data` GitHub Actions workflow.

| file | source | licence |
|---|---|---|
| `gbif_psittaciformes.csv` | [GBIF occurrence API](https://api.gbif.org/v1/occurrence/search), parrots (order Psittaciformes) in the study box; 44,702 eBird records | per record; eBird Observation Dataset CC BY 4.0, [doi:10.15468/aomfnb](https://doi.org/10.15468/aomfnb) |
| `inat_psittaciformes.csv` | [iNaturalist API](https://api.inaturalist.org/v1/observations), 8,023 records (7,019 used); no observer names kept | per record (CC0 / CC BY / CC BY-NC) |
| `effort_aves_1km.csv` | counts of all bird records per cell from the same two APIs | counts only |
| `eaton_fire_2025_perimeter.geojson` | [CAL FIRE FRAP California Historic Fire Perimeters](https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/California_Historic_Fire_Perimeters/FeatureServer/0), Eaton 2025, 14,056 acres | CC BY 4.0 |
| `tiger2024_places_aoi.geojson` | [US Census TIGER/Line 2024 places](https://www2.census.gov/geo/tiger/TIGER2024/PLACE/) | public domain |
| `osm_*.geojson` | [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass: roads, parks, landmarks | ODbL 1.0 |

Study box: 34.08–34.24° N, 118.22–118.02° W. Records are summarised by site
and cell; no observer is named.

## Reproduce

```bash
pip install -e ".[test]"
pytest
python scripts/analyze_public_records.py
python scripts/make_figures.py
python scripts/make_more_figures.py
python scripts/make_animations.py
python scripts/field_triangulation.py
```

To refresh the raw data, run the **fetch-data** workflow from the Actions
tab.

## References

- Garrett, K. L. (1997). Population status and distribution of naturalized
  parrots in southern California. *Western Birds* 28(4): 181–195.
- Ramirez, A. N. et al. (2024). *Diversity and Distributions* 30: e13817.
  [doi:10.1111/ddi.13817](https://doi.org/10.1111/ddi.13817)
- eBird Observation Dataset, Cornell Lab of Ornithology, via GBIF.org.
- NOAA National Centers for Environmental Information and British
  Geological Survey (2024). World Magnetic Model 2025 (WMM2025), used through
  the `pygeomag` package.

## Also in this repository

- `06-dead-ends-and-unresolved.md`: a template for writing up the side
  questions that did not work out.

## Figure index

All figures are made by scripts in `scripts/` from the files in `data/`.
Animated SVGs use SMIL, need no JavaScript, and loop; a viewer that does not
animate SVG shows the last frame.

| file | what it shows | script |
|---|---|---|
| `fig0_banner` | headline map and numbers | `make_more_figures.py` |
| `anim1_roost_shift.svg` | dusk counts, one roost season per frame | `make_animations.py` |
| `fig1_roost_shift_map` | dusk counts before vs after the fire | `make_figures.py` |
| `fig2_roost_timeline` | evenings per season at each site | `make_figures.py` |
| `fig3_effort_corrected_change` | parrot share of bird records, burned vs unburned | `make_figures.py` |
| `fig4_field_plan` | planned parks and predicted bearings | `field_triangulation.py` |
| `fig6_monthly_calendar` | evenings per month at the two main sites | `make_more_figures.py` |
| `anim2_cumulative_evenings.svg` | running total of evenings at each site | `make_animations.py` |
| `fig7_flock_sizes` | size of every dusk count at the ten busiest sites | `make_more_figures.py` |
| `fig8_dusk_timing` | checklist start times relative to sunset | `make_more_figures.py` |
| `anim4_dusk_clock.svg` | the same, swept through the evening | `make_animations.py` |
| `fig9_site_changes` | evenings gained and lost at every site | `make_more_figures.py` |
| `fig10_inat_evenings` | iNaturalist dusk records near both sites, 2019–2026 | `make_more_figures.py` |
| `anim5_inat_city_hall.svg` | iNaturalist evenings at City Hall by month | `make_animations.py` |
| `fig11_species` | species in eBird and iNaturalist | `make_more_figures.py` |
| `fig12_records_per_year` | growth in reporting, 2000–2026 | `make_more_figures.py` |
| `fig13_method_diagram` | declination and wedge crossing (predictions) | `make_more_figures.py` |
| `anim3_bearings_h1_h0.svg` | predicted readings under H1 and H0 | `make_animations.py` |
| `fig5_field_triangulation` | the fix drawn from the bearings in `data/field/observations.csv` | `field_triangulation.py` |

## Licence

Code: MIT (see `LICENSE`). Data keep their own licences, listed above.
