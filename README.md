# FLEX OSS Guardian

[🇹🇷 Türkçe](README.tr.md) · [Rule reference](docs/rules.md) · [GitHub Actions](docs/github.md) · [Android](docs/quickstart-android.md)

Find accidental disclosures and packaging mistakes before merging a change. Guardian checks a local directory or compares two snapshots, then shows the file, line and a suggested fix. It never needs a GitHub token or a running service.

**Python 3.11+ · 20 checks · No runtime dependencies · MIT**

## Try it in under a minute

From this project's root, run the built-in example. It uses five virtual files and writes nothing by default.

```sh
python -m flex_guardian demo
```

Two findings from the example show why the checks work together.

| Location | Check | What to do |
| --- | --- | --- |
| `bot.py:3` | `ENV001` · Low | Add the missing variable name to the environment template. |
| `bot.py:4` | `PY001` · High | Remove the log statement that prints a sensitive value. |

Now check a folder you maintain, or compare a proposed change with its base.

```sh
python -m flex_guardian scan ../my-app
python -m flex_guardian review ../before ../after --fail-on medium
python -m flex_guardian rules
```

The two review folders are ordinary directories. Guardian does not invoke Git, install target dependencies, run build scripts or import target modules. Start the command in a trusted directory. Pass the candidate as an argument.

## What makes a finding new?

If a contributor adds a comment above a pre-existing warning, the line number moves. Guardian matches the warning by its path, rule and private in-memory context. That shifted warning stays out of the new findings. Adding a second occurrence or replacing one embedded value with another creates a new finding. A file rename also counts as new.

A change in one file can affect another. Removing a name from the root `.env.example` can create a finding in an unchanged Python file that reads it. This is why both folders are checked in full.

## Pick a report

```sh
python -m flex_guardian demo --format html -o demo.html
python -m flex_guardian scan ../my-app --format json -o findings.json
python -m flex_guardian review ../before ../after -f markdown -o review.md
python -m flex_guardian scan ../my-app -f sarif -o findings.sarif
```

Use a new output filename for each report. The text, Markdown and self-contained HTML views are for people. JSON and SARIF 2.1.0 retain the complete collected list for tools. Add `--lang tr` for Turkish. Reports omit source excerpts and matched values, but paths and line numbers are visible.

| Exit | Meaning |
| --- | --- |
| `0` | Completed below the chosen threshold, or report-only mode. |
| `1` | At least one finding reached the threshold. The report is still available. |
| `2` | Incomplete scan, invalid arguments or I/O error. Inspect the diagnostic before using the result. |

## Install a command

To make the CLI available outside the source tree, run the following from a trusted copy in an activated virtual environment.

```sh
python -m pip install .
flex-guardian --version
flex-guardian scan ../my-app --config guardian.example.toml
```

The direct module command above works offline. Building the package may require downloading build tools. The project includes packaging metadata for a future release. Install from this source until a distribution is verified.

## Scope and limitations

- Common literal credentials, private-key headers, credentials in URLs and selected service-token formats.
- Python logging, application debug flags, missing environment-template entries and local environment file handling.
- Python requirements, JavaScript dependency declarations, selected GitHub Actions settings and container recipes.
- Local heuristics can miss findings or flag harmless code. There is no CVE lookup, credential validation, Git-history analysis or proof of safety.

Read the [CLI guide](docs/usage.md) for limits and policy options, [design notes](docs/architecture.md) for matching, and [security policy](SECURITY.md) before sharing a report.

## Contribute

Run `python -m unittest discover -v` from the repository root. The test suite uses only the standard library. See [contributing](CONTRIBUTING.md) and the [changelog](CHANGELOG.md).

Licensed under the [MIT License](LICENSE).
