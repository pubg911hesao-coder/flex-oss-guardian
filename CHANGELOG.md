# Changelog

## 1.0.0 — initial source distribution

This entry describes the source bundle. A registry release is a separate step.

### Repository checks

- Added 20 checks for accidental disclosures, Python runtime settings, environment templates, package declarations, workflow settings and container recipes.
- Added cross-file comparison between Python environment reads and the root template.
- Added two-directory review with duplicate-aware matching and separate counts for retained and removed findings.

### User interface

- Added Turkish and English terminal, HTML, Markdown, JSON and SARIF reports.
- Added an in-memory demo, a rule catalog and an explicit TOML policy.
- Added read-only GitHub workflows for verification, review and repository scans.

### Known limitations

- The scanner processes text snapshots. It does not resolve dependencies or read Git history.
- A renamed file can produce new findings. YAML and container checks cover common line-based forms.
- Paths remain visible in reports. Use neutral filenames in public examples.
