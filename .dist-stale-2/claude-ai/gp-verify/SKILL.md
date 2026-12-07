---
name: gp-verify
description: Screenshots a built game at every target resolution and scores each screen against a numeric UI rubric, writing production/06-verify/verify-report.md. Use when a build exists and the UI needs checking, when asked whether the screens look right, or after fixing a reported defect. Do not use to write the UI (use gp-build) or to tune difficulty (use gp-balance).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "6"
  produces: production/06-verify/verify-report.md
allowed-tools: Read Write Edit Bash Skill
---

# Verify (stage 6 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

This stage exists because "I checked it and it looks fine" is not a check.
Everything here is measured, and the result is pass or fail.

## Checklist

- [ ] 1. Capture every screen at every target resolution
- [ ] 2. Score each against the rubric
- [ ] 3. Compare against the approved mockups
- [ ] 4. Write the report
- [ ] 5. If anything failed, hand back to gp-build and repeat

## 1. Capture

Resolutions, at minimum: 1080x1920 portrait, 1920x1080 landscape, 800x600
portal iframe, 2048x1536 tablet. Save to `production/06-verify/shots/` named
`<screen>-<width>x<height>.png`.

Drive the already-open Unity editor through the Unity CLI; `unity command
script eval` sets the Game View size and calls `ScreenCapture.CaptureScreenshot`
in seconds, where a batchmode rebuild costs minutes. A Unity MCP server with a
game-view screenshot tool is the alternative and returns the image directly.

Never pass `-nographics` to a run that needs screenshots — nothing renders and
you will score blank images.

For a WebGL build, serve it locally and screenshot the canvas inside an
iframe the size the portal uses.

## 2. Score

Open `references/ui-rubric.md` and apply it to every captured image. Look at
each image. Do not infer a screen's state from the code that produced it —
the defect that prompted this stage's existence was invisible in the source
and obvious in a screenshot.

## 3. Compare to the approved mockups

Each screen has an approved mockup in `production/04-design/mockups/`. Note
every place the build diverges. A divergence is a build defect by default; if
the mockup turns out to be wrong, that is a `gp-design` revision and the user
approves it again.

## 4. Report

Write `production/06-verify/verify-report.md`: a table of screen, resolution,
pass or fail, failed check numbers, and the one-line fix. Then a verdict line:
`PASS` only when every screen passes at every resolution.

## 5. Loop

On `FAIL`, state the defects and invoke `gp-build` to fix them, then run this
stage again. Do not advance a failing build. On `PASS`:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set verify draft
```

and invoke `gp-balance`.

## Reference files

- `references/ui-rubric.md` — read before scoring; it holds every threshold.

## Gotchas

- Resizing the window is a real test case. Layouts built against one reference
  resolution break at the other aspect, and a portal iframe is not the shape
  you developed in.
- Screenshot the menu and non-gameplay screens too.
