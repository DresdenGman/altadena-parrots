# 06 · Dead ends, failures and unverified leads

> **Status: template.** Everything below the line in each section is a prompt
> for the person who did the work to answer *in their own words*. No attempt
> listed here has been written up on anyone's behalf, and none of the
> numbers, dates or outcomes has been filled in. Delete a section rather
> than leave it vague; an honest "I never got this far" is worth more than a
> polished guess.

Field research rarely hits on the first try. This page keeps the attempts
that failed, stalled or could not be tested, because the reasons they
failed are themselves findings: a sensor that changed mode, a reference
archive that does not exist, an outdoor signal drowned by noise.

---

## 1 · The green-wave timing that stopped working

*Topic: whether consecutive signals on one arterial run on a shared cycle
length and fixed offsets (a "green wave").*

Background that is safe to cite: corridor coordination with a common cycle
and offsets is standard practice, and many cities switch to detector-actuated
or "free" operation at night, which would invalidate a daytime timing table.
California agencies' signal-timing sheets are public records
(California Public Records Act, Gov. Code §7920.000 et seq.).

Prompts:
- Which corridor and which intersections? How many evenings / which hours?
- How did you time it (stopwatch, phone video, what counted as "start of green")?
- What period or offset did you think you had found, and from how many cycles?
- What exactly broke the pattern, and at what clock time? What did you see that
  told you the controller had changed mode (e.g. a green that waited for a car,
  saw-cut loop detectors in the pavement)?
- What would a proper test need (timing sheets via a records request, a full
  24-hour log, more corridors)?
- Raw data file, if any: `data/dead-ends/green-wave/…`

## 2 · Mockingbird "car-alarm fossils" (recorded, not datable)

*Topic: whether the car-alarm phrases in a Northern Mockingbird's repertoire
can be dated to the era when those alarm models were common.*

Background that is safe to cite: Northern Mockingbirds are open-ended vocal
learners that mimic mechanical sounds, including car alarms.

Prompts:
- How many recordings, where, when, with what device? Same bird or different birds?
- Which alarm-like phrases did you hear (describe the sequence, not a brand you
  can't confirm)?
- How did you make the spectrograms (window length, mel or linear, software)?
- Why can't they be dated? (e.g. no reference library of 1990–2010 alarm
  sounds with known dates; unknown age of the bird; no way to rule out a
  newer car with an old-style siren.)
- What would make it testable (a dated alarm-sound archive, a banded bird of
  known age, repeat recordings over years)?
- Where the audio lives, and its licence: `data/dead-ends/mockingbird/…`

## 3 · T vs Y junctions in dried mud (too noisy outdoors)

*Topic: whether the ratio of 90° (T) to 120° (Y) crack junctions records how
many wet–dry cycles a patch of mud went through.*

Background that is safe to cite: cracks formed in one drying meet earlier
cracks at about 90°; repeated wetting and drying rotates junctions toward
120° (used to infer wet–dry cycling on Mars).

Prompts:
- Which sites, after which rain, how many photos, how many junctions measured?
- How did you measure angles (by hand on a print, ImageJ, a script)?
- What contaminated the signal (roots, gravel, footprints, tyre marks) and how
  did you notice?
- Did you try a controlled tray of clay at home? If not, would you?
- Photos: `data/dead-ends/mud-cracks/…`

## 4 · Anything else that didn't work

Use the same five questions: *what I expected → what I did → what I saw →
why it doesn't hold up → what would fix it.*

---

## What this repository deliberately leaves out

Some patterns that turn up in early notebooks are real but already well
documented by others, so re-measuring them adds little that is new:

- **Benford's law** (leading digits of naturally occurring numbers).
- **The Kelvin wake angle** (~19.47° = arcsin(1/3) for deep-water waves behind
  a slow boat or duck; narrower for fast hulls, per Rabaud & Moisy 2013).
- **The "10 feet from the butt" brand on wood utility poles** (an industry
  marking convention, ANSI O5.1).
- **Yellow tracking dots from colour laser printers** (documented by the EFF
  in 2005).

This repository keeps only entries where original data were collected or a
local pattern was checked against public records.
