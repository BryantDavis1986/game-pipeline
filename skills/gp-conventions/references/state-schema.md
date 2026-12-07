# pipeline.json schema

## v1

```json
{
  "schema_version": 1,
  "slug": "pixel-proof",
  "title": "Pixel Proof",
  "created_at": "2026-12-06T00:00:00+00:00",
  "stages": {
    "<stage-name>": {
      "index": 1,
      "status": "not-started | draft | awaiting-approval | approved | done",
      "gate": true,
      "artifact": "production/01-concept/concept.md",
      "approved_at": null,
      "approved_digest": null
    }
  }
}
```

`approved` is a gated stage signed off by the user; `done` is an automatic
stage that finished itself with `state.py complete`, which refuses to run on a
gated stage. Both let the pipeline advance; only `approved` means a human
looked.

`approved_digest` is the first 16 hex characters of the artifact's SHA-256 at
the moment of approval. If the artifact's current digest differs, the file has
changed since the user approved it — say so rather than treating the approval
as still valid.

Stage order is fixed in `STAGES` in `scripts/state.py`. Gated stages are listed
in `GATES` in the same file. Changing either is a schema change: bump
`SCHEMA_VERSION` and write a migration, because the gate hook indexes stages by
the `NN-` prefix on the folder name.

## Migrating

There are no earlier versions yet. When v2 exists, this file gains a section
mapping v1 fields to v2 and a note on what `state.py migrate` does.
