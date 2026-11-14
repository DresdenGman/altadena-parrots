# Figure style

The figures (static PNG/SVG and the animated SVGs) share one palette and type
scale with ghost-hydrants, so the two projects sit together on the site.

| role | value |
|---|---|
| before the fire | `#257de0` |
| after the fire | `#f47230` |
| third categorical slot (vantage points) | `#00b894` |
| ink (titles) | `#191919` |
| secondary text | `#666666` |
| muted | `#8c8c8c` |
| grid / axis edges | `#e6e6e6` |
| surface | `#ffffff` |
| fire perimeter fill / edge | `#d9d9d9` / `#8c8c8c`, hatched, never a data colour |

Type: DejaVu Sans; 9 pt base, 11 pt bold left-aligned titles, 6-8 pt notes
and credits. Static figures are saved at 220 dpi as PNG + SVG. The animated
figures are SMIL SVGs built by hand in `make_animations.py`: 19 pt titles,
12 pt labels.

Change maps use the diverging ramp blue -> neutral grey -> red
(`#0f4a96 -> #519ced -> #efefef -> #f08a8b -> #a3262a`). The fire perimeter is
always grey with a 45-degree hatch.
