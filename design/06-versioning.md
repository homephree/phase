# 06 — Versioning

PHASe uses [Semantic Versioning 2.0.0](https://semver.org/): `MAJOR.MINOR.PATCH`. The first version is **0.1.0** [A36].

## What is versioned

One version covers the whole scheme: the design, the schemas, the models and the tests. It is recorded in three places, which
`python tools/check.py` keeps in agreement:

| where | what it holds |
|---|---|
| `VERSION` | the current version, alone on one line |
| `CHANGELOG.md` | what changed in each version, newest first |
| a git tag | `v<version>` on the commit that released it, for example `v0.1.0` |

`design/README.md` states the version it describes. **Schema ids carry no version** ([A8], [01](01-modularity.md)): a model
names `phase-health`, not `phase-health-0`. A model that needs to pin a release does so by the repository version.

## What changes the number

While `MAJOR` is 0 the scheme is not yet stable, and the rules are:

| change | bumps | examples |
|---|---|---|
| **breaking**: a model that worked would no longer check | `MINOR` | adding a required property to a core class; renaming a class or property; moving an aspect to another concern; removing a module |
| **new capability** | `MINOR` | a new module; a new mixin; a new composite |
| **compatible addition or correction** | `PATCH` | an optional property; a new subclass; a fixed test; a corrected document |

The compatibility rules are those of [A12] ([01](01-modularity.md)). `PATCH` never breaks a model.

**1.0.0** is reached when the core, the mixins and at least one composite are built, the scenarios of stages 0 to 3
([05](05-plan.md)) pass, and there is a process for releases. After 1.0.0 a breaking change is a `MAJOR` bump and
belongs in a new schema id.

## Releasing

1. Move the entries under `[Unreleased]` in `CHANGELOG.md` to a new heading `[X.Y.Z] - date`.
2. Set `VERSION` to `X.Y.Z` and the version stated in `design/README.md`.
3. Run `python tools/check.py`, which includes the version check.
4. Commit as `Release X.Y.Z`, tag it `vX.Y.Z` (annotated), and push the commit and the tag.

## Gulliver

PHASe's version is independent of Gulliver's. The repository records the Gulliver it is tested with in `tools/gulliver-version`;
CI downloads that release. Update the file to move to a newer Gulliver.
