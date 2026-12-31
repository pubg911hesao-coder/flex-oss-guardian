# Contributing

A useful contribution starts with a reproducible maintenance problem. If the problem involves confidential material, follow [SECURITY.md](SECURITY.md) first.

## Run the project

Use Python 3.11 or later. Work from the repository root.

```sh
python -m unittest discover -v
python -m flex_guardian demo --lang tr
python -m flex_guardian scan . --fail-on high
```

For formatting and coverage, activate a virtual environment first.

```sh
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
python -m coverage run -m unittest discover
python -m coverage report
```

The development tools are optional. CI checks for at least 90% coverage of the package. Coverage measures which code ran. It cannot measure the fraction of real problems detected.

## Propose a rule

1. Give a small fictional case where the check should fire and a similar case where it should remain silent.
2. Define a stable rule ID, severity and actionable remediation in both languages in `flex_guardian/catalog.py`.
3. Keep source data inside the check. Return a rule ID, a one-based line number and only the minimal internal context needed for comparison. Keep network and subprocess calls out of checks.
4. Include tests for the positive case, the near miss and the behavior when an existing occurrence moves to a new line.
5. Update [the reference](docs/rules.md) and both READMEs if the public behavior changes.

## Before opening a pull request

Keep the patch focused. State which Python versions and platforms you ran. Verify that exports contain no source excerpts. Do not attach private project paths, live credentials or reports from other people's repositories.

For a false positive, include the rule ID, a synthetic input and the result you expected. A regression test is especially helpful.
