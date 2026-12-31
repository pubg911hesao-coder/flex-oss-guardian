# Command line guide

[Overview](../README.md) · [Türkçe](usage.tr.md) · [Rules](rules.md)

Use `python -m flex_guardian` in the root of this source tree or `flex-guardian` after installing a trusted copy with `python -m pip install .`. For Windows installations with the Python launcher, try `py -3.12 -m flex_guardian` if Python 3.12 is installed.

## Commands

| Command | Purpose | Default threshold |
| --- | --- | --- |
| `scan [path]` | Check one directory. Defaults to the current directory. | `high` |
| `review BASE HEAD` | Scan both folders and report unmatched findings in HEAD. | `high` |
| `demo` | Scan five in-memory fixtures. | `never` |
| `rules` | Print the rule catalog and remediation advice. | None |

```sh
python -m flex_guardian --version
python -m flex_guardian --help
python -m flex_guardian review --help
python -m flex_guardian scan . --fail-on medium --exclude "vendor/*" --exclude "generated/*"
```

Use `--lang en` or `--lang tr` before or after the command. Argument names, rule IDs, severity keys and JSON field names are stable across languages. The interpreter supplies some help headings.

## Policy

Start with [guardian.example.toml](../guardian.example.toml). Policies are read only when named by `--config`. This keeps policy selection separate from inspected data.

```toml
[guardian]
fail_on = "high"
max_kib = 1024
max_files = 20000
exclude = ["vendor/*", "generated/*"]
disable = []
```

```sh
python -m flex_guardian scan ../project --config guardian.example.toml
python -m flex_guardian review ../base ../head --config guardian.example.toml --fail-on medium
```

- `--fail-on low` fails on any finding. `medium` includes medium and high findings. `high` includes high findings only. `never` keeps the report and disables threshold failure. An incomplete result always returns 2.
- `--max-kib` accepts integers from 1 through 4096. `--max-files` accepts 1 through 100000. Limits apply separately to each directory.
- Scalar command-line options override the policy. Each `--exclude` appends a pattern.
- Paths use forward slashes relative to the root. Patterns follow case-sensitive Python `fnmatchcase` rules. A star can cross directory boundaries. Match the directory itself to skip traversal. `vendor` skips the root vendor directory. `*.log` skips matching files at any depth. Quote patterns so the shell leaves them intact.
- `disable` is an array of known IDs. A typo, unknown key, invalid type or policy over 64 KiB returns an error. Keep exceptions under review.

## File handling

The scanner includes ordinary hidden files. It skips version-control metadata, common dependency and cache directories, local report folders, symbolic links, special files and NUL-bearing binary data. The complete directory list is in [paths.py](../flex_guardian/paths.py). A local `.gitignore` is consulted by `ENV002` only. It does not remove files from scanning.

UTF-8, UTF-8 with BOM and UTF-16 with BOM are supported. A size limit, unreadable entry, unsupported text encoding, invalid Python file or malformed Node manifest produces an incomplete result. Python checks follow the syntax supported by the interpreter running Guardian.

Hard limits per snapshot are 256 MiB read, 150,000 directory entries, depth 80, 100,000 lines per file, 32,768 characters per line and 10,000 distinct collected findings. Limits are processing safeguards. They are not a sandbox.

## Outputs

Use `-f` or `--format`. To save a report pass `-o` or `--output` followed by a **new** file in an existing directory. Use a dedicated directory outside the scanned tree or `.guardian-reports/`. Shell redirection can overwrite files independently of the CLI.

| Format | Use |
| --- | --- |
| `text` | Default, terminal-friendly summary with remediation. |
| `html` | Responsive offline page without scripts or external assets. |
| `markdown` | Job summaries and local reviews. |
| `json` | Schema version 1 with stable field names, counts, file statistics, findings and problems. |
| `sarif` | SARIF 2.1.0 with relative file locations and tool execution notifications. |

Human-readable views display the first 300 findings and first 300 diagnostics. JSON and SARIF include every collected result up to the processing limits. The path and rule fields are useful for triage. Never infer safety from a zero exit code alone.

## Reproducible comparison

Run this in a temporary location with the installed command. The small example has no real credentials.

```sh
mkdir before after
printf 'print(token)\n' > before/app.py
printf '# New comment\nprint(token)\napp.run(debug=True)\n' > after/app.py
flex-guardian review before after --fail-on medium
```

The earlier log warning is retained. Only `PY002` is new. The command returns 1 because the threshold is medium. Read [the comparison design](architecture.md) for edge cases.
