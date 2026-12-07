---
name: gp-ship
description: Runs the pre-release gates and publishes a game to its stores, recording what went where in production/09-ship/ship-record.md. Use when a verified, balanced build is ready to release, to check it against store requirements, or to upload a new version. Do not use to prepare listing copy and clips (use gp-marketing).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "9"
  produces: production/09-ship/ship-record.md
allowed-tools: Read Write Edit Bash Skill
---

# Ship (stage 9 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

## Checklist

- [ ] 1. Wire the real SDKs and keys
- [ ] 2. Build per platform
- [ ] 3. Run the gates
- [ ] 4. Ask for approval
- [ ] 5. Upload, record, stop

## 1. Real SDKs

Stubs become real here. Per platform, check that the thing the host page needs
is actually loaded, not merely detected — a game that looks for a portal SDK
nobody injected reports "no portal" and serves zero ads, silently.

Turn off test ad units. Confirm `game.json` ad ids are the live ones.

## 2. Build

One build per platform in `platforms`. Record each artifact's path and size.

## 3. Gates

Hard stops. Any failure means no upload.

- `gp-verify` last reported `PASS` on the current build, not an earlier one.
- `gp-balance` targets met.
- Initial download within the platform's current limit. Verify the number
  against the store's own documentation today; these change.
- Every asset in `production/LICENSES.md` has a licence that permits
  commercial release.
- The build matches the monetization model the platform allows. An ads build
  does not go to a store that prohibits ad-funded games.
- No blocking dialog on failure; audio mutes while an ad plays, where required.

## 4. Approval

Uploading is public and mostly irreversible. Present: the platforms, the
artifact and size for each, the gate results, and what the user will need to do
by hand. Then stop and ask them to run `/game-pipeline:gp-approve ship`.

Never upload on your own judgement that the gates look fine.

## 5. Upload

Use each store's own tooling or portal. Do not enter payment details, card
numbers or tax identifiers — stop and hand those to the user. Where a store
requires a first manual upload before automation works, say so rather than
retrying.

Write `production/09-ship/ship-record.md`: platform, version, artifact, size,
date, URL, and anything left outstanding. Then invoke `gp-track`.

## Gotchas

- Some portals run a limited-traffic test before full release. That window is
  the measurement `gp-track` needs; note the date it starts.
- Store review can reject on things no local gate catches. Record the rejection
  reason in the ship record so the next of the ten games avoids it.
