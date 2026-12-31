# How Guardian compares a change

[Usage](usage.md) · [Checks](rules.md) · [Contributing](../CONTRIBUTING.md)

A snapshot is a directory of local files. The process needs neither a Git client nor a remote service. Two different versions of the same repository can be reviewed even when the input came from separate source archives.

## Processing path

1. The command parser selects a language, report format and trusted policy. It reads no configuration from the candidate automatically.
2. The file iterator traverses names deterministically, checks metadata, skips links and bounds the bytes read. The root must be a directory. Relative paths always use forward slashes.
3. Text rules examine each supported document. Python uses the standard AST. Node manifests use the JSON decoder. A parsing error marks the report incomplete while other checks continue.
4. The environment pass associates literal Python environment reads with the root template. It retains the first read per file and key until the scan finishes.
5. The engine converts each match into a rule, path, line number and private comparison signature. Rendering uses an explicit list of fields. The content, comparison key and signatures stay out of exports.
6. The CLI renders results before returning the threshold status. The output switch creates a fresh file exclusively.

## Why a multiset?

Consider these two source snapshots.

| Earlier location | Later location | Outcome |
| --- | --- | --- |
| `app.py:6` | `app.py:9` | Same log call moved down three lines. One existing finding. |
| — | `app.py:12` | Another identical log call. One new finding. |
| `jobs.py:2` | — | The original finding disappeared. |

A simple set would lose the duplicate. Guardian counts how many times each identity appears in the base. As each head finding is visited, it consumes one remaining match. Only unmatched head findings reach the threshold check. Two identical triggers of the same rule and context on one physical line are treated as a single location.

The internal identity combines the relative path, the rule ID and a keyed signature of a check-specific context. Text checks generally use the trimmed source line. Python literals, Node declarations and template reads can use structured context. A fresh key is shared by the two sides of one comparison and never included in the report. No history database is needed.

### Trade-offs

- A rename or a changed line can produce both an added and a removed finding.
- Identical occurrences are interchangeable. A duplicate's reported location is the unmatched occurrence in sorted order.
- The changed-file count compares decoded text for scanned files, including additions and deletions. Encoding-only changes can be ignored.
- Ignored, binary and link counts shown for a review refer to the candidate. The number of scanned base files is reported separately. Problems from both sides are labeled.
- A change to the template can affect a Python file whose own text did not change. Both directories are checked with the same policy.

## Using the package from Python

```python
from pathlib import Path

from flex_guardian.config import Policy
from flex_guardian.reports import render
from flex_guardian.review import review

report = review(Path("base"), Path("candidate"), Policy(fail_on="medium"))
print(render(report, "markdown", "en"), end="")
raise SystemExit(report.status())
```

Use the rendering API to export reports. Generic serialization of internal objects bypasses the field selection applied by the public renderers.

## Tests worth reading

- [Duplicate and template changes](../tests/test_review.py)
- [File boundaries and processing limits](../tests/test_files.py)
- [Redaction and renderer behavior](../tests/test_reports.py)
- [CLI exits and output protection](../tests/test_cli.py)
