# Security and privacy

## Report a problem privately

Use the repository's **Security → Report a vulnerability** option if the owner has enabled private reporting. Otherwise ask the maintainer for a private channel without disclosing the details. Avoid posting credentials, private paths or sensitive reproductions in a public issue.

Include the affected version, platform, expected behavior and a minimal synthetic example. If a real credential was exposed, follow the provider's revocation and replacement process promptly. Deleting a file from a working tree does not remove it from earlier commits.

## Trust boundary

- Run a trusted copy of Guardian from a trusted directory. Pass the inspected tree as data. Never install a candidate package just to scan it.
- A scan reads local text. No network service, telemetry, credential checks, package installation or execution of target modules is part of the scanner.
- Generated reports contain relative paths, locations, rule messages and aggregate counts. Paths themselves can be sensitive. Reports never deliberately include source lines or matched values.
- The checker skips links, junctions where identified and nonregular files. Use a stable snapshot owned by the job. Concurrent replacement of directories, hard links, unusual filesystems and malicious inputs are outside the isolation guarantees.
- Python AST and JSON parsing consume resources. Limits reduce accidental overload. Run untrusted snapshots in a resource-limited, disposable environment without secrets. The scanner is not a sandbox.
- Use an explicit trusted configuration. A candidate's policy file cannot silently disable checks. A candidate with control of a workflow can change what that workflow runs. Review workflow changes and protect the base branch.

## Interpreting results

A passing threshold only describes the checks that ran. Binary files, ignored directories and Git history are outside normal coverage. A partial scan returns exit code 2. Investigate any skipped or malformed files before relying on the result.

See [GitHub secure use guidance](https://docs.github.com/en/actions/reference/security/secure-use) and [GitHub private reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability).
