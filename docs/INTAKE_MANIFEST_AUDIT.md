# Local intake manifest integrity audit

The local acquisition workflow writes a JSON manifest beside each downloaded snapshot. This audit command checks those manifests against local files without publishing, modifying or interpreting dataset values.

## Run

~~~bash
python scripts/audit_intake_manifests.py
~~~

To audit another local directory:

~~~bash
python scripts/audit_intake_manifests.py --root path/to/external-data
~~~

## Checks performed

- Required manifest fields are present and have basic valid types.
- Referenced files exist and remain inside the selected audit directory.
- SHA-256 checksums match the referenced files; unreadable files are reported as audit errors rather than terminating the audit.
- For CSV snapshots, the normalized header and number of data rows match the manifest.

The tool reports an error and exits non-zero when a manifest or file fails an integrity check. It does not change files.

## Important limits

A successful audit proves only that the local file matches its manifest. It does **not** verify publisher authenticity, source accuracy, licence permissions, indicator definitions, geographic coverage, comparability or research suitability. It never changes `local_snapshot_pending_human_review` to an approved status. Human review remains mandatory before any dataset is used.

Third-party snapshots must remain under the Git-ignored `data/external/` directory and must not be committed to GitHub.
