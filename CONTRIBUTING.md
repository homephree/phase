# Contributing

Thanks for looking. PHASe is a small project with a single maintainer, so please open an issue to discuss anything larger
than a fix before you spend time on it.

## How a change is made

PHASe grows from tests: a class, property or reference enters a schema only when an example or a test needs it
([design/05-plan.md](design/05-plan.md)). So a change to a schema comes with the test or example that needs it, and keeps to
the rules in [design/02-core.md](design/02-core.md) and [design/03-mixins-and-profiles.md](design/03-mixins-and-profiles.md):

- the core stays small and text only; a link is an owned reference, and a relationship type is used only for a link with properties;
- a profile class extends the core class it is a kind of, and applies the mixins with discipline (a design or an actual; every figure a record or a forecast);
- each example stays small, tells the one Brackenshire story, uses only made-up names, and answers a question in its test file;
- a property name keeps one meaning and one range across every schema.

## Before you open a pull request

```
python tools/gen_views.py       # if you changed a schema, a viewpoint or an example
python tools/gen_problems.py    # if you changed a problem model
python tools/check.py           # must end "ok"
```

CI runs `tools/check.py` on Linux, macOS and Windows; a pull request needs it green, and a review from the maintainer, before it
is merged. Record a decision that changes the design in [design/07-register.md](design/07-register.md), and the change in
[CHANGELOG.md](CHANGELOG.md) under `[Unreleased]`.

## What not to send

No real personal data, and nothing confidential, commercially sensitive or not yours to share: not in a model, an example, an
issue or a pull request. Examples use invented places, bodies and people.

## Sign-off

Sign your commits with `git commit -s`. That adds a `Signed-off-by` line certifying the
[Developer Certificate of Origin](https://developercertificate.org/): that you wrote the change or have the right to submit it
under the project's licence. CI checks every commit in a pull request for it.

## Licence

Contributions are accepted under the Apache License 2.0 (see `LICENSE`).
