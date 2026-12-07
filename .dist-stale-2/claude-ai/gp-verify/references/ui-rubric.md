# UI rubric

Pass or fail, measured. Used by `gp-verify` against screenshots of the build,
and by `gp-design` against mockups, so a design cannot pass a bar the build is
then held to.

## Contents
- Hard failures
- Measured checks
- Judged checks
- Per-platform extras

## Hard failures

Any one of these fails the screen outright.

| # | Check | Threshold |
|---|---|---|
| H1 | Text overlapping other text or a control | zero instances |
| H2 | Content clipped by the viewport at any target aspect | zero instances |
| H3 | Interactive element partly off-screen | zero instances |
| H4 | Text contrast against its own background | 4.5:1 normal, 3:1 for large text and UI component boundaries |
| H5 | Touch target smaller than the floor | 48x48 dp Android, 44x44 pt iOS |
| H6 | Gap between adjacent touch targets | 8 dp minimum |
| H7 | Body text below the legible floor at the smallest target resolution | 11 px effective |

H4, H5 and H6 come from the platform accessibility guidelines (Android's 48dp
and 8dp spacing recommendation, Apple's 44pt default, WCAG 1.4.3 and 1.4.11
contrast ratios). They are not stylistic preferences.

## Measured checks

| # | Check | Threshold |
|---|---|---|
| M1 | Every value traces to a token in design.md | no ad-hoc colours or sizes |
| M2 | Spacing is a multiple of the grid | 8 px default |
| M3 | Typefaces in use | 2 maximum |
| M4 | Distinct colours outside the palette | zero |
| M5 | Primary call to action per screen | exactly 1 |
| M6 | Safe-area insets respected | notch and home indicator clear |

## Judged checks

Scored 1-5; below 3 fails. Say *why* in one line each.

| # | Check |
|---|---|
| J1 | A first-time player can tell what to do without reading instructions |
| J2 | The active element is the most visually prominent thing on screen |
| J3 | Filled, empty and disabled states are distinguishable at a glance |
| J4 | The screen reads at thumbnail size |
| J5 | It does not look like an engine default |

J4 matters commercially: portal and store listings show the game small, and it
is the first thing a player sees.

## Per-platform extras

**Web portal** — initial download within the portal's current limit (verify
it; these change), audio muted while an ad plays, no blocking dialog on error,
runs on a low-end machine.

**Android** — works at 16:9 through 21:9, back gesture handled, no text
clipped at the largest system font scale.

## Reporting

For each screen and each aspect: the resolution, pass or fail, every failed
check by number, and a one-line fix. A failure is not a judgement call to argue
with; it is a defect with a number.
