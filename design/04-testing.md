# 04 — Testing the design

The design is meant to be expressive, clear and testable. Testable means that each claim in it is a `gulliver test`.
A test file names no model or schema: the target is given when the tests run, so one test file can check several
configurations. (See `gulliver doc test`.)

A test is either a SPARQL query with its expected answer, or a check of the target with an expected verdict. It can be
skipped with a reason, or expected to fail with a reason; an expected failure that starts passing is reported, because
the claim that it fails is then out of date.

## Four kinds of target

| target | what the tests check |
|---|---|
| a **schema** module (`@phase`, `@phase-health`) | the shape of the vocabulary itself |
| a **model** that applies a set of modules | that the modules behave as a set |
| an **example** written in PHASe | that it uses every class and property it is the example of (`tests/model/coverage.test.yaml`), and that it answers the question a specialist would ask of it (`examples/<name>/<name>.test.yaml`) |
| the **whole story**, every example imported into one model | that the modules hold together (`tests/schema/all-modules.test.yaml`) and that a question can cross profiles (`examples/brackenshire.test.yaml`) |

## Schema tests

Queries over a schema's own classes (a schema is its own `default:`). `tests/schema/core.test.yaml` holds the core to its three rules: the catalogue of 28 classes in seven concerns, that the
core is flat, that it has no relationship types, that it is text only, the eight text properties, the reference names, and that no class is an island. `tests/schema/profiles.test.yaml` runs against
every profile: each class is described and in a concern, the mixins are abstract, a design is not an actual, every class with a figure says record or forecast, and a relationship type has properties.
The numbered claims below are the original sketch.

| id | claim | design rule |
|---|---|---|
| S1 | every class extends `Element` and has exactly one package, its concern | A13 |
| S2 | every class has a description | readability |
| S3 | every mixin is abstract | A19 |
| S4 | no class IRI is declared by two module ids | A7 |
| S5 | no property name is declared with two ranges | A9 |
| S6 | a profile's classes each have a parent in the core or another module, and none shares a name with a core class | A25 |
| S7 | a combined class extends each facet its name or description claims | A30 |
| S8 | module imports form no cycle, and the core imports nothing | A3 |

S4 and S5 check across modules, so they run against a model that names every module: a check across modules needs them all
loaded, and a single schema's view does not show another's declarations [A32]. S5 is built: `tests/schema/all-modules.test.yaml`
runs against `examples/brackenshire.model.yaml`, which imports every example and so names every module (`tools/check.py` confirms
that it does). The same file lists the profile classes that add only a name [A66]. Whether a query can see which id declared a
class (S4) remains to be confirmed; `tools/check.py` holds the part of it a query cannot see, that no list of values shares a
name with a class.

## Model tests

These run against small models that apply several modules. Each is a test file written at core level, so it names no profile.

| id | claim |
|---|---|
| M1 | core-level queries give the same answer on models with different profile sets ("every Outcome" finds a plain `Outcome` and a `HealthOutcome`) |
| M2 | every `Actual` that has a recorded design `conformsTo` a design-level element; every design-level element has `abstraction`, and an actual does not carry it |
| M3 | where `realises` is set, the target is more abstract than the source |
| M4 | a model that does not name a profile cannot use its types (a check test that expects rejection) |
| M5 | an element typed through a profile still has the core's required `name` (guards the shared namespace, A5) |
| M6 | a class with no profile extension, such as Law, is used as it is; it needs no mixin (A19, A22) |

M1 and M6 are built on the core example, in `examples/core/core.test.yaml`, which also checks that the example is one connected piece. Every
example is held by `tests/model/coverage.test.yaml` to use every class and property of what it exemplifies; the business case example also runs
`tests/model/business-case.test.yaml`. M1 is also asked of the whole story: a query for what hinders the objective, written in the core's terms,
finds the executive's `Condition` and public health's `Inequality` (`examples/brackenshire.test.yaml`). M5 needs no test of its own: `name` is required, so the check in `model-is-sound` enforces it. M1 has also been shown on a toy: one test file, two models, both passing the outcome test.

## Question tests

An example is there to show what a profile is for, so each has a test file beside it that asks what its specialist would ask
[A65]: is the year's forecast spending within the budget (finance), which special category data passes between systems and under
what agreement (digital), which services run from a building in poor condition (estates). A test tagged `question` is shown on the
example's page with the answer the model gives, and the test fails if the answer changes. Because a profile's example imports
the core example, most questions cross from the profile into the core.

## Scenario tests

Each problem in `design/problems_solved/` was compiled, by an agent or a person, into a world and a test file (until 0.8.0 in `examples/scenarios/<concern>/`). There is one per concern, using the core alone (A42), and the tests are written from each question's expected answer, not from the query. Tests that should hold for *any* model are kept apart and are few (`tests/model/any-model.test.yaml`: the model is sound, every element belongs to a concern, no two elements of a class share a name); they run against every world. PHASe is then judged like any
other candidate language: by how many of the scenarios it answers, and where it has to fall back on a stretch, an expected
failure or a skip. The scenarios drive the schema [A18]: a property enters the core only when a scenario test needs it.

## Test-first

Each module's tests are written before the module, and marked `skip` with a reason until the module exists. A test that cannot
run yet is recorded, not forgotten, and un-skipping it is the first sign that the module is in [A33].

Because a test file names no target, the pairing of test files with the targets they run against has to be written down
somewhere. It is written in one place, `tools/check.py` [A34], which CI runs on Linux, macOS and Windows.

## Where tests live

```
tests/
  schema/        core.test.yaml, run against @phase; profiles.test.yaml, run against every profile;
                 all-modules.test.yaml, run against the model that imports every example
  model/         any-model.test.yaml (what holds for every model) and business-case.test.yaml (what holds for every business case),
                 run against each example that has the thing; M4 to come
examples/
  <example>/     the model, the questions it answers (its test file) and its generated page: core/ and one folder per profile
  brackenshire.* the model that imports every example, and the questions that cross them
```

## Not yet testable

- Leaving one property out of a model and re-running (needs property-level `retract` in Gulliver).
- Noticing that a test is stale against the text it was derived from.
- Anything that depends on Gulliver Roadmap items 17 and 18.
