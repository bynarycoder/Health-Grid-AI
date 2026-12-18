# GRID3 facility counts: Yola North and Yola South

The two figures that were outstanding in the technical sections, with the source and method behind them.

## The numbers

| | |
|---|---|
| Facilities recorded in Yola North and Yola South | **164** |
| With usable coordinates | **161 (98.2%)** |
| Without coordinates | **3** |
| Yola North | 81 (79 with coordinates) |
| Yola South | 83 (82 with coordinates) |

## Source

- **Dataset:** GRID3 NGA Health Facilities v4.0
- **Publisher:** CIESIN, Columbia University, via the Humanitarian Data Exchange (HDX)
- **Release date:** 10 November 2026
- **Downloaded:** 10 December 2026, state-level release (`State_GRID3_NGA_health_facility_v4_0.zip`), Adamawa file
- **Licence:** Creative Commons Attribution 4.0 (CC BY 4.0): attribution required, no share-alike
- **Nature of the data:** GRID3 states the dataset is "a non-exhaustive, non-validated geographic representation of health facility points". The counts below describe what GRID3 holds, not what exists in Yola.

**Attribution line, exactly as it appears in the interface:**

> GRID3 NGA Health Facilities v4.0 (CIESIN, Columbia University, CC BY 4.0)

## Method

1. Downloaded the state-level GeoPackage from HDX on 10 December 2026; recorded the release date above.
2. Filtered the Adamawa file on `state_standard = 'Adamawa'` and `lga_standard IN ('Yola North', 'Yola South')`. Matching was exact on the LGA strings as published; no fuzzy matching, so no facility was pulled in from a neighbouring LGA.
3. Counted all matching records, including those without coordinates.
4. Applied the coordinate rule: a record has usable coordinates when **both** `latitude` and `longitude` are present, non-zero, and inside Nigeria's bounding box. Nothing was imputed, interpolated from a ward centroid, or taken from another source.
5. Grouped the same filtered set by facility type, ownership and ward.
6. Re-read the three records without coordinates individually and confirmed they are genuinely blank in the source, not a parsing failure.

Reproduction: `python count_grid3_yola.py State_GRID3_NGA_health_facility_v4_0.zip`

## What else the layer holds for the pilot area

**By facility type (as published):** Primary Health Center 58 · Clinic 26 · *no type recorded* 17 · Maternity Home 16 · Health Post 14 · Hospital 14 · Health Center 7 · Specialist Hospital 2 · Primary Health Clinic 2 · Nursing/Convalescent Home 2 · and six records with a single unique value each.

**By ownership:** Public 104 · Private 44 · *no value recorded* 16.

**Ownership type in more detail:** unknown 52 · state government 45 · *blank* 36 · for-profit 21 · local government 5 · military 3 · federal government 2.

**Functional status:** functional 66 · unknown 82 · *blank* 16, meaning GRID3 does not confirm operational status for the majority of the pilot records.

## Three things worth stating in the proposal

1. **17 of 164 records have no facility type** and 16 have no ownership value. The interface will show these as "not recorded" rather than assigning a guess, which is the same rule applied everywhere else.
2. **One ward label in Yola South is inconsistent** with the facility's actual position (six records carry a ward name that matches a different LGA, while their coordinates sit inside Yola). This is a source anomaly, not something we corrected; correcting it silently would make our data disagree with the published layer.
3. **Two facility names appear twice** in the pilot area. They are kept as separate records pending field verification; automatic de-duplication would delete a real facility with a common name.

None of these change the two headline figures. They are the kind of thing the verification workflow exists to resolve, and it is better to name them now than to be asked later.

## Boundaries

This count uses public data only. No Partner data was accessed, requested or processed, and nothing derived from it appears here. The number of facilities **with services, contact numbers or opening hours** is zero, because GRID3 does not carry those fields. That gap is what the pilot is designed to display honestly, and what the Partner's data exists to fill.
