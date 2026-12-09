# Compiling a problem into tests

For an agent, or a person, asked to *compile a problem for a language*. A problem is a Gulliver model
(`problem.schema.yaml`): prose about a scenario, the needs it puts on a modelling language, and
the questions to be answered, with their expected answers. A language is any schema. Your job is to
find out, by writing and running tests, what that language can and cannot say about the problem.

This mapping needs judgement. Nothing derives the tests from the problem mechanically, and nothing
should.

## You are given

- a **problem** model (read it with `gulliver describe @policy-problem`);
- a **language**: one or more schemas (`gulliver describe @<id>`, `gulliver view @<id>`, and
  `gulliver query @<id> --sparql ...` over the schema itself, to see what it has);
- the formats you write: models (`gulliver doc yaml-model`) and tests (`gulliver doc test`).

## You produce, for that language

1. **A world**: a model file `fixtures/<problem>.<lang>.model.yaml` that says the scenario's world in the
   language's own terms. It must pass `gulliver model`.
2. **A test file** `tests/<lang>/<problem>.test.yaml`. It names no model or schema: it will be run against the
   world with `gulliver test @<world-id> --tests tests/<lang>/<problem>.test.yaml`.
3. **A report back** (in your reply, not in the problem): where the problem text was ambiguous and what you
   assumed; where the language had no construct; where you had to stretch one.

## Rules

1. **Cover every question.** Each `Question` has at least one test whose `covers` lists its id. If the
   language cannot say it, write a test anyway:
   - a best-effort query that must fail, with `xfail: <why>`, naming what the language lacks. If the
     language later gains the construct, the test starts passing and the run says so (`xpass`); or
   - `skip: <why>` when there is nothing sensible to ask.

   Never drop a question silently.
2. **Take the expected answer from the problem, not from your query.** Write `expect.rows` from the
   question's `expected` text first. If your query then disagrees, the world, the query or your reading is
   wrong. Do not edit the expectation to make a test pass. If the problem itself is unclear, say so in your
   report.
3. **"And no other" means exact.** Rows are compared as a set, so list every expected row.
4. **Say the world as a modeller using this language would.** Do not add constructs or facts only to make
   a question answerable. Where you improvise (a status derived from dates, a supplier carried by a relation
   meant for something else), do it, and say so in that test's `rationale`. A stretch is a finding.
5. **Do not look at other languages' worlds or tests.** Each language is compiled on its own, or the
   comparison measures you, not the languages.
6. **Tests are independent of the world.** No model or schema ids in a test file. Queries use `default:`
   and the labels the world declares, as `gulliver query` does.
7. **Needs.** Each `Need` has an `example`. For each need a question leans on, add a small test that puts the
   example to the world, with `covers: [<need id>]`. For a need the language has no construct for, that test
   is an `xfail`.
8. **Record where it came from.** In the test file: `about: "<problem id> (<file>); compiled by <who>, <date>"`
   and, on every test, `covers`. Add a `rationale` to every test where you made a choice. Tag a test
   `approximate` when you stretched a construct, `exact` when the language says what the problem means.
9. **Do not change the problem or the language's schema.** If the language has no construct, that is the
   answer, not a reason to extend it. (Inventing a language is a different job, done from the needs alone,
   by someone who has not seen the questions.)
10. **Check your work.** `gulliver model <world>` must pass. `gulliver test @<world-id> --tests <file>
    --format text` must show no `fail`, no `error` and no `xpass`. Every test is a pass, an `xfail` or a `skip`.

## A shape to follow

```yaml
id: policy-scenario
about: "policy-problem (design/problems_solved/policy.problem.model.yaml); compiled by an agent"
tests:
  - id: model-is-sound
    check: true
    expect: {accepted: true}
  - id: q1-capabilities-with-no-live-support
    covers: [q1]
    tags: [approximate]
    rationale: "No status in UAF: 'live' is a start date with no end date; the deployment is an ActualResource the organisation is responsible for."
    query: |
      SELECT ?answer WHERE { ... }
    expect:
      rows: [Information Governance]
  - id: q4-exchanges-under-no-standard
    covers: [q4, n-exchange-data-standard]
    xfail: "UAF's exchange is a bare relationship; it cannot say which data it carries or which standard it follows."
    query: |
      SELECT ?answer WHERE { ... }          # the best that can be asked
    expect:
      rows: ["OldChart > Meridian EPR : Clinical letters"]
```

## What you report back

- **Ambiguities** in the problem, and what you assumed. These are the most useful thing you can give.
- **Gaps**: needs the language has no construct for, and the questions that blocks.
- **Stretches**: constructs used for something nearby, and how it changes what a test means.
- **Outcome**: how many tests pass, are expected to fail, or are skipped.

## Not supported yet

- Leaving a fact out of the world and re-running (mutation); there is no `retract` of a single property.
- Noticing that a test is stale against a changed problem. `covers` and `about` carry the link; nothing checks it.
