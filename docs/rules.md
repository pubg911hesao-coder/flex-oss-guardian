# Rule reference

[Usage](usage.md) · [Türkçe kullanım](usage.tr.md)

Run `python -m flex_guardian rules --lang tr` for Turkish titles and fixes. Identifiers are stable. The severity is a default review priority. Every match requires human judgment.

## Source and configuration

| ID | Level | Trigger and scope |
| --- | --- | --- |
| SEC001 | High | A likely sensitive name paired with a literal in Python assignments, dictionary entries or call keywords. Other text uses simple quoted assignments and selected config formats allow bare values. Common placeholders are ignored. |
| SEC002 | High | A textual private-key header, including common algorithm-prefixed headers. A header alone does not establish the presence of a usable key. |
| SEC003 | High | A URL containing a username and an apparent literal password. |
| SEC004 | High | A string matching one of a small set of service-token shapes. No checks are sent to a provider. |
| PY001 | High | Direct arguments to `print` and common logging methods named like sensitive variables, including simple attributes, subscripts and f-strings. |
| PY002 | Medium | Literal `debug=True` on selected app constructors or run calls. |
| ENV001 | Low | A literal name read via `os.getenv`, `os.environ.get` or `os.environ[...]` is absent from a root `.env.example`. Enabled only when that template exists. |
| ENV002 | Medium | A local `.env` variant lacks a matching root ignore entry. Sample, template, example and dist suffixes are skipped. |

Python checks use the standard AST. A malformed file produces a diagnostic and still receives text checks. Dynamically constructed values, aliases, generic string formatting and indirect data flow can evade these patterns. The environment check approximates common root ignore patterns. It does not determine whether Git already tracks a file.

## Packages

| ID | Level | Trigger and scope |
| --- | --- | --- |
| DEP001 | Medium | A requirements or constraints declaration without an exact version. Ranges may be intentional for library inputs. |
| DEP002 | High | An HTTP source in covered Python or Node dependency declarations. |
| DEP003 | Medium | A pip trusted-host directive in a covered file. |
| DEP004 | Medium | A recognized Git source without a full commit ID. |
| JS001 | Medium | An empty, wildcard, latest, next or x dependency declaration in supported Node sections. |
| JS002 | Low | A package whose name ends in `-internal` omits `private: true`. This naming convention is only a hint. |

Python checks target `requirements*.txt`, `constraints*.txt`, corresponding `.in` files and text inputs under a requirements folder. Node checks read `dependencies`, `devDependencies` and `optionalDependencies` from `package.json`. Repeated JSON keys can make the line estimate point to an earlier declaration. Guardian does not install dependencies, read live advisories, verify versions or guarantee reproducible builds.

## GitHub Actions and containers

| ID | Level | Trigger and scope |
| --- | --- | --- |
| CI001 | Medium | A remote workflow step lacks a full commit pin. Local and Docker references are skipped. |
| CI002 | High | An explicit `permissions: write-all` field. |
| CI003 | Medium | An actions/checkout step lacks an explicit `persist-credentials: false` entry in the recognized step body. |
| CTR001 | Medium | An image without a tag or digest, or one using the latest tag. Known aliases, variables and scratch are skipped. |
| CTR002 | Medium | The final stage explicitly selects root or UID 0 as its last user. Base-image defaults are unknown. |
| CTR003 | High | A build argument or environment declaration uses a likely secret name. |

The workflow reader recognizes common block-style lines in `.github/workflows` and looks ahead up to 80 lines for a checkout setting. It does not parse general YAML, expressions or reusable-workflow semantics. Container checks read individual Dockerfile or Containerfile instructions. Multiline instructions, inherited settings and build-time substitutions may need manual review.

For advice on keeping action references current, see [GitHub's secure use reference](https://docs.github.com/en/actions/reference/security/secure-use).
