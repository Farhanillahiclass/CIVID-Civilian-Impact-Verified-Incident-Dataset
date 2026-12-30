# External aggregate data (local only)

This folder is reserved for locally acquired, reviewed third-party aggregate datasets.

- Downloaded source files and generated manifests stay on the researcher's machine.
- Do not commit third-party data files to this public repository.
- Keep each source in its own subfolder and preserve its original filename.
- Store source URL, publisher, version/snapshot, retrieval time, licence, attribution, row count, column list and SHA-256 in the local manifest.
- Do not combine conflict, health, disaster and displacement measures into one total.
- Do not import person-level records, social-media posts, exact incident coordinates or sensitive free text.
- Community mirrors are derivatives, not independent corroboration.

See `scripts/acquire_public_aggregates.py` and `docs/DATA_INTAKE_GUIDE.md`.
