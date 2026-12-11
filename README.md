# PHASe — Public Health Architecture Scheme

A modelling scheme for strategic planning in public health: a set of small, composable [Gulliver](https://github.com/homephree/gulliver)
schemas, with the examples and tests that hold them in shape.

**Version 0.12.0**, a design draft. See [CHANGELOG.md](CHANGELOG.md). Please read the [disclaimer](DISCLAIMER.md) before relying on anything here.

## What it is

- **The core** is the executive model of a plan: 29 classes under seven concerns (Interest, Policy, Planning & Investment, Delivery,
  Operations, Control, Evidence & Research). Every property is text, and every link is a reference owned by the class it is a fact about.
- **Mixins** say whether a thing is a design or an actual, and whether a value is a record or a forecast.
- **Profiles** extend core classes with what a specialist needs to judge a strategic prospect: policy lab and business case for executives;
  digital, finance, commercial, clinical, research, workforce, population health, portfolio and estates.

[views/README.md](views/README.md) draws the scheme: the concerns and how they connect, then each concern and each profile.
[examples/README.md](examples/README.md) shows it in use: one made-up story, told by the core and then by each profile, with the questions each answers.
[design/README.md](design/README.md) explains it in a few minutes and says how to read the rest.

## Layout

```
schemas/         the vocabulary: core/, mixins/ and profiles/
viewpoints/      a viewpoint per concern of the core, for drawing a model one concern at a time
views/           the views of the schema: an overview, a page per concern and a page per profile, generated as Markdown with diagrams
examples/        one made-up story: the core example, and one example per profile that builds on it, each with a page; start at examples/README.md
tests/           tests of the schema (schema/) and of any model written in it (model/); each example's own questions are beside it
design/          the design, versioning and the register of assumptions; problems_solved/ holds the problems the core was built against
tools/           check.py, gen_views.py, gen_problems.py, assumptions.py (Python 3, standard library only); gulliver-version
gulliver.yaml    the library path: where Gulliver finds schemas, viewpoints and examples by id
```

## Use

You need Python 3.9 or later and Gulliver, either on the `PATH` or named by `GULLIVER`. CI uses the release in
[tools/gulliver-version](tools/gulliver-version), from [Gulliver's releases](https://github.com/homephree/gulliver/releases).

```
python tools/check.py           # everything CI checks: version, register, schemas, models, tests, and that generated files are current
python tools/gen_views.py       # regenerate every view after changing a schema, viewpoint or example
python tools/gen_problems.py    # regenerate the problem pages after changing a problem model
python tools/assumptions.py     # list the register; give a status (open, assumed, ...) to filter
```

The tools run the same on Linux, macOS and Windows (use `py` or `python3` for `python` where that is how Python is installed).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes come by pull request; CI must pass and the maintainer reviews every change.
Security issues: see [SECURITY.md](SECURITY.md).

## Licence

Apache License 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE). The licence grants no right to use the name PHASe to suggest
endorsement of a derived work.
