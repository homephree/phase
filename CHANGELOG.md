# Changelog

All notable changes to PHASe are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) (see [design/06-versioning.md](design/06-versioning.md)).

## [0.13.0] - 2026-12-12

`Problem` is retired from the core (A67). This breaks a model that uses it.

### Changed

- Core: `hinders` moves from `Problem` to `Condition`, and `Intervention.remediates` now points at a `Condition`. A problem is a condition that hinders an objective.
- Population health profile: `Inequality` is a kind of `Condition`.

### Removed

- Core: `Problem`. A model retypes the element as `Condition`; its `hinders` and what `remediates` it are unchanged. The core has 28 classes, and no class in one concern is a kind of a class in another.

## [0.12.0] - 2026-12-11

The name clashes fixed, the profiles trimmed, and the examples rewritten as one story with a page and a question each (A65, A66). Several changes here break an existing model: see Changed and Removed.

### Added

- A test that a property name has one range wherever it is declared, in the core, a mixin or a profile (A9): `tests/schema/all-modules.test.yaml`. `tools/check.py` also fails if a list of values shares a name with a class.
- A question test beside every example (`examples/<name>/<name>.test.yaml`): what its specialist would ask, with the expected answer. `tools/check.py` fails if an example has none.
- A page for every example (`examples/<name>/README.md`), generated from the model and its tests: its picture, the questions it answers with the answers the model gives, and its elements. `examples/README.md` tells the story and shows how the examples build on each other.
- `examples/brackenshire.model.yaml`, which imports every example, and `examples/brackenshire.test.yaml`, three questions that cross from one profile to another.
- Digital profile: `ApplicationActual.hosting` (it was on `Platform`).

### Changed

- The examples tell one made-up story, the Brackenshire joint care programme. Each profile's example imports the core example, adds only what its specialist adds, and points at the core's elements. The models are laid out one property group to a line.
- Core: `Project.delivers` is renamed `introduces`, because `Programme.delivers` points at an intervention and a name has one range. A model renames the reference on its projects.
- Business case profile: on `BusinessCaseObjective`, `realisedBy` is renamed `service` and `basis` is renamed `statedAs` (its list of values is now `ObjectiveKind`).
- Estates profile: `CapitalScheme.changes` is renamed `facilities`; the list of values `Condition` is renamed `PhysicalCondition`, so it no longer shares a name with the core class.
- Digital profile: `ApplicationActual.partOf` is renamed `componentOf`.
- Workforce profile: `Post.within` is renamed `organisation`; `Role.group` now points at a core `Staff`.
- Clinical profile: `CarePathway.cohort` now points at a core `Population`.
- Research profile: `Study.tests` now points at a core `Claim`, as the policy lab's `Pilot.tests` does.
- Portfolio profile: `Stage` extends `Element`, not `Project`, so a count of projects does not count stages.

### Removed

- Profile classes that added only a name a reference already gave: `DiagnosticService` and `PatientCohort` (clinical), `Hypothesis` (research), `StaffGroup` (workforce), `Method` (portfolio). A model retypes such an element as the core class: `ClinicalService`, `Population`, `Claim`, `Staff`.
- Digital profile: `Platform`, `ApplicationActual.hostedOn` and `ApplicationActual.supplier`.
- Portfolio profile: `Requirement` (with `arisesFrom` and `metBy`) and `Stage.method`.
- Business case profile: `EconomicCase.benefits` and `FinancialCase.costs`, and the two tests that kept them equal to the preferred option's. A case's benefits and costs are those its preferred option yields and incurs.
- The `gulliver view` drawings beside each example (`*.view.yaml`, `*.view.html`): the generated pages replace them.

## [0.11.0] - 2026-12-11

Four points of the core settled (A64). Nothing here breaks an existing model.

### Added

- Core: `Problem.hinders`, to an `Objective`; `Control.enforces`, to a decision or a standard (a test for any model holds it to those); `Service.requires`, to a `Capability`.

### Changed

- Core: `Problem` is now a kind of `Condition`, so an option can be limited by a problem or set out to change one.
- Core: `Control`, `Strategy`, `Option` and `Capability` are described more exactly. A control is a safeguard or check; a strategy is the standing approach and an option a candidate way of carrying it out; a capability links an investment to the services that need it.
- The business case example no longer gives a strategy and an option the same name, and its commercial case points at a sourcing strategy of its own.

## [0.10.1] - 2026-12-10

### Changed

- The views of the schema are now Markdown pages with diagrams that GitHub draws in place: an overview (`views/README.md`: the concerns and how they connect, one thread through them, an index), a page per concern (`views/concerns/`) and a page per profile (`views/profiles/`). Each draws every reference, which the earlier views could not, and lists the classes with their values and references. `tools/gen_views.py` draws them from the schemas.

### Removed

- The earlier schema views in `views/` (`*.view.yaml` and `*.view.html`): they showed classes with no links between them. The example views are unchanged.

## [0.10.0] - 2026-12-09

### Changed

- Business case profile: `EconomicCase.constraints` is renamed `conditions`, to match the core's `Condition`. A model that uses `constraints` renames the reference.

## [0.9.0] - 2026-12-09

`Condition` replaces `Constraint` in the core (A63).

### Added

- Core: `Condition`, a fact about the setting that bears on what can be done (A63). `Option` gains `favouredBy` and `changes`, both to a `Condition`.

### Changed

- `limitedBy` (on `Programme` and `Option`) now points at a `Condition`. The business case profile's `constraints` and `budgets` do too, and the finance profile's `Budget` is a `Condition`.

### Removed

- Core: `Constraint`. A model that uses it retypes the element as `Condition`; `limitedBy` is unchanged. This breaks such a model, hence the new minor version.

## [0.8.1] - 2026-12-09

First public version. The repository starts from this version; earlier history is not published.

### Changed

- CI uses Gulliver 0.15.2, now public, and fails if it cannot be downloaded (it skipped the check while Gulliver was private). No token is needed.
- `.gitignore` covers `.expert/` and `exports/`.

## [0.8.0] - 2026-11-22

Prepared to be a public repository (A61, A62).

### Added

- Apache License 2.0 (`LICENSE`), `NOTICE` (with the Green Book's Open Government Licence attribution) and `DISCLAIMER.md`.
- `CONTRIBUTING.md` (pull requests, Developer Certificate of Origin sign-off, no real or confidential data), `SECURITY.md`, `CODE_OF_CONDUCT.md`,
  `.github/` (CODEOWNERS, a pull request template, Dependabot for actions) and CI: `tools/check.py` on Linux, macOS and Windows against the
  Gulliver release named in `tools/gulliver-version`, and a sign-off check on every pull request commit.
- De minimis examples, all made up: `examples/core/` uses every core class and property in one connected story, and `examples/<profile>/` every
  class and property of one profile. Each has its generated view. `tests/model/coverage.test.yaml` holds them to it.

### Changed

- The tools are Python 3 with the standard library only, so they run the same on every platform: `tools/check.py` (was `check-all.sh` and
  `check-version.sh`), `tools/gen_views.py` (was `views/gen_views.sh`; now also draws each profile and each example, and `--check` fails on a
  stale view), `tools/gen_problems.py` (was `gen_scenarios.py`) and `tools/assumptions.py` (was `assumptions.sh`).
- The problems in `design/problems_solved/` use a made-up partnership, Brackenshire, in place of Riverside.

### Removed

- Every earlier example: the seven concern scenario worlds and their tests, Riverside, the Sheffield Teaching Hospitals case (a real organisation)
  and the small profile examples.
- `.obsidian/` from the repository; `.gitignore` now also covers editor settings, local Claude settings and `NOTES-*.md`.

## [0.7.0] - 2026-11-21

The core becomes a sharp executive model, the profiles are rebuilt by derivation, and the mixins are applied with discipline (A56 to A60).

### Changed

- **Core: 44 classes become 29** (A56). Merged: Consequence into Outcome, Preference into Need, Quality into Measure, User into Population. Cut: Interest, Delivery (the classes) and Authority.
  Moved to profiles: Asset, Contingency, Stage, Method, Requirement, Component, Incident, Result. Capability no longer extends Asset. Every definition is one sentence.
- **Links are owned references** (A57). The core's 35 relationship types and the 10 of `phase-links` become 33 reference names on the classes they are facts about; `phase-links` is gone. In a model
  they are written under `references:` and queried as plain triples. New: `Policy.sets`, `Programme.hasProject`, `Programme.delivers` (an Intervention), `Programme.dependsOn`, `hasOption` on a
  Programme or a Project (was `optionFor`, programmes only), `Project.delivers` (a System), `Project.hasMilestone`, `Capability.realisedBy`, `Intervention.incurs` and `Capability.incurs`.
  `Population.needs` replaces `heldBy`; `ownedBy` replaces `accountableTo`; `incurs` replaces `hasCost`; `System.operatedBy` replaces `operates`.
- **Eight text properties** (A58): Decision.date, Milestone.date, Risk.likelihood, Risk.impact, Measure.target, Option.status, Cost.amount, Benefit.amount.
- **Mixins** (A59): `Time` gains a required `basis` (Record or Forecast). Tests hold that a design is not an actual and that every class with a figure applies Time.
- **Business case profile**: a tight summary. TheoryOfChange, Input and Plan go; the cases point only at core classes; `BusinessCaseObjective.realisedBy` names the service that realises an objective.
- The seven concern scenarios, their problems and tests are rewritten for the new core. Riverside and Sheffield are rewritten on the new profiles; figures are now numbers that tests add up.

### Added

- **Eleven profiles** in `schemas/profiles/` (A60): policy lab, business case, digital, finance, commercial, clinical, research, workforce, population health, portfolio, estates.
- `examples/core-on-a-page/`: one connected model that uses every class and reference of the core, with a test that says so. `examples/profiles/`: a small model for each profile the business cases do not use.
- `tests/schema/profiles.test.yaml`, run against every profile. Views of each profile in `views/`.

### Removed

- `schemas/links/`, `examples/example_profiles/`, `examples/core-sample/`, the stale Riverside `scenario.md` and `report.html`, and `tools/gen_report.py`.

## [0.6.2] - 2026-11-04

### Changed

- The core is reshaped (A55). Policy: Law, Intention and `derivedFrom` go; Objective is no longer a Policy; Problem and Intervention are new, Strategy is an Intervention, `hasConsequence` runs from an
  Intervention, and `remediates` (Intervention to Problem) is new. Interest gains Authority. Operations loses Design and `designedAs`. The folder `schemas/phase/` is `schemas/core/`. The built profiles are now `examples/example_profiles/`.
- Repaired to follow: the policy scenario is rewritten around objectives, a problem, interventions and consequences; the operations scenario loses its design; the core sample, Riverside and Sheffield lose their
  Intention and Law; the example profiles lose `givesEffectTo` and the Law target of `imposedBy`. The core and link tests follow, and the views are regenerated.

## [0.6.1] - 2026-11-04

### Added

- `examples/sth-t3-epr/`: the Full Business Case for the Sheffield Teaching Hospitals T3 Programme Electronic Patient Record (2014), recorded in PHASe, with a README of what it found
  and `tests/model/sth-t3-epr.test.yaml` (18 tests, each broken on purpose once).
- `models/riverside-business-case/`: an invented Riverside business case on the new profiles (three options, SMART objectives, requirements, all three budgets), with 9 tests of its own; and `tests/model/business-case.test.yaml`, 16 tests that hold for any business case, run against Riverside and Sheffield.
- `phase-business-case` (A50, A52): the business case and its five cases, extracted for what bears on the system's architecture and not re-created. The business case points down to its
  cases; nothing points back up. It is its own concern, so its elements extend Element.
- `phase-commercial`: `SourcingStrategy` (a Strategy: category, buy or build). `phase-financial`: `TransformBudget`, `RunBudget`, `MaintainBudget` (Constraints that fund deliveries, services and systems) (A54).
- Core: `Capability` (a kind of Asset), `Control`, and `mitigatedBy` (Risk to Control).

### Changed

- The folders are tidied (the repository is for a schema; models belong to projects). `models/`, `scenarios/` (the Riverside prose), `reports/` and the model tests move into `examples/<example>/`, each
  with its own tests; the scenario worlds and their tests are `examples/scenarios/<concern>/`. `problems/` and the generated scenario prose become `design/problems_solved/`. `viewpoints/` stays the viewpoint definitions; `views/` is new, the views they draw (YAML and HTML) and `views/gen_views.sh`, which generates them.
  `tests/` keeps the tests of the schema and the tests that hold for any model. `gulliver.yaml` and `tools/check-all.sh` follow. No schema or model changed.


- Risk moves from Delivery to Control (A51). `affects` is folded into the link `threatens`, which now also reaches Delivery and Output. The delivery scenario loses its risks; the control scenario gains
  two, one mitigated and one not.
- The core stays text only (A53): values (amounts, dates, ranges) will come as extensions. `phase-economic`, and the classes of `phase-commercial` and `phase-financial`, are removed.

## [0.6.0] - 2026-11-01

### Added

- `phase-economic`: the economic case, split out of `phase-strategic-planning` (A49). The classes are unchanged but for the prefix; the Riverside model and tests follow.
- The financial, commercial and strategic management profiles are built to the headings of the 2026 Green Book's Table 2 and chapter 10 (A49): `PublicSectorCost`, `FundingSource`,
  `FinancialImpact`; `ProcurementStrategy`, `ServiceRequirement`, `RiskAllocation`, `ChargingMechanism`, `ContractualArrangement`, `PersonnelImplication`; `GovernanceRole`,
  `ManagementPlan`, `BenefitTarget`, `PlannedEvaluation`. Riverside has an example of each, and ten tests (affordability, the financial impact recomputed, every risk allocated, a target for each
  cash-releasing benefit, an evaluation plan that draws on the theory of change, and the headings).

### Changed

- `phase-links` is cut from 20 relationships to 10, the ones that two or more profiles need. The other ten are declared by the profile that uses them (`contributesTo`, `bringsAbout`, `imposedBy`
  in strategic planning; `introduces`, `retires` in economic; `delivers`, `arisesFrom` in digital; `partOfProgramme`, `givesEffectTo`, `reportsOn` in strategic management). `introduces` and `retires` now
  start from an `AppraisalOption`. The core is unchanged.

## [0.5.0] - 2026-11-01

### Added

- The Green Book business case in `phase-strategic-planning` (A45, `design/08-green-book.md`): the business case and its stage, the five cases as dimensions, a theory of
  change, SMART objectives, critical success factors, the options framework and the shape of the shortlist, ratings of options against factors, capital, operating and
  maintenance costs, cash-releasing, non-cash-releasing and unmonetised benefits, optimism bias, discount factors, and option results (NPSV and others, with a sensitivity
  scenario). Every class refines a core class.
- Two links, `bringsAbout` (Output to Outcome) and `qualityOf` (Quality to Element); and `leadsTo` in the core also reaches an Outcome.
- Placeholder profiles `phase-organisation-design` and `phase-clinical` (A46).
- Seventeen tests for the Green Book concepts in the Riverside case, tagged `green-book`; the model gains a business case, objectives, ratings, discount factors and results.

### Changed

- Green Book words: `RecurrentCost` is `OperatingCost`; `CashableBenefit` and `NonCashableBenefit` are `CashReleasingBenefit` and `NonCashReleasingBenefit`; `AppraisalOption.baseline`
  is `role` (business as usual, do minimum, preferred way forward and others) with a `status`. The links module has 20 links.

## [0.4.0] - 2026-11-01

### Added

- `phase-links` (`schemas/links/`): eighteen relationships between concerns and no classes, in a module of its own that a library can omit or replace (A44).
  Tests in `tests/schema/links.test.yaml`, and three in the Riverside tests (every link used; each joins different concerns; the core's relationships stay within one).
- Placeholder profiles `phase-commercial`, `phase-financial` and `phase-strategic-management`, with no classes and a header saying what each will likely hold (A43).

### Changed

- Profiles are by function (A43). `phase-tier` is gone: its six tiers are in `phase-digital`. `phase-economic` is now `phase-strategic-planning`.
- The properties `introduces`, `retires` (strategic planning) and `deliveredBy` (digital) are now links (`introduces`, `retires`, `delivers`). Riverside is updated.
- Riverside names the links and every profile; the model labels are `links`, `digital`, `splan`, `smgmt`.
- Register: A43, A44, and O14 (does the core need an organisation?).

## [0.3.2] - 2026-11-01

### Changed

- The Riverside model uses the core's relationships (44 links; 35 of the 36 relationships, all but `contradicts`), and has a test that the case is linked.

## [0.3.1] - 2026-11-01

### Added

- Thirty-six relationships in the core, within the concerns, each declared in its concern's part-file (A41). Links between concerns are
  left for a separate file a library can omit or replace.
- Seven scenarios, one per concern, using the core alone (A42): a problem model each in `problems/` (with the `problem` language copied from the
  capability-model-comparison work, and `COMPILING.md`), the prose in `scenarios/`, a world each in `models/scenarios/`, and a test file each in
  `problems/language_tests/` (every question and every need has a test).
- `tests/model/any-model.test.yaml`: three tests that hold for any model; `tools/gen_scenarios.py` writes the scenario pages.
- A core test pinning the relationship catalogue.

### Changed

- `problems/` is now `scenarios/` for the prose (the Riverside business case moved there); `problems/` holds the problem language and models.

## [0.3.0] - 2026-11-01

### Changed

- A concern is a `package`, not a class (A13). The abstract roots are gone (`InterestElement`, `DeliveryElement`, `OperationsElement`,
  `ControlElement`, and the single abstract `PlanningInvestment` and `EvidenceResearch`); each core part-file states `package: <Concern>` once,
  and every aspect extends `Element` or its concern's own class. Needs Gulliver 0.12.0 for the file-level default `package`.
- The core tests ask about packages: every class extends Element, has exactly one concern, the seven concerns, the catalogue. The Riverside
  coverage test and the core-sample concern query do too.
- The viewpoints select by package, so they draw the core's own classes only; the report draws each concern with `--type`, which reaches the
  profiles' subclasses.

## [0.2.2] - 2026-10-31

### Added

- A viewpoint for each concern, `viewpoints/phase-<concern>.viewpoint.yaml` (seven), for `gulliver view @model --viewpoint phase-delivery`.
- `tools/gen_report.py` writes `reports/riverside-business-case.html`: the scenario, the economic answer, each concern's view of the Riverside world, and the test results.

### Changed

- Service moved from Delivery to Operations, so it stays in exactly one concern (A13).

## [0.2.1] - 2026-10-29

### Added

- The first scenario, `problems/riverside-business-case.md`: a digital and an economic business case for replacing an electronic
  patient record, with three options.
- Three mixins in `schemas/mixins/` (`phase-abstraction`, `phase-actual`, `phase-time`) and three profiles in `schemas/profiles/`
  (`phase-tier`; `phase-digital`, a function profile; `phase-economic`, a function profile for the economic case). Each is limited to what
  the scenario's tests needed (A18, A38 to A40).
- The world, `models/riverside-business-case/riverside-digital-economic.model.yaml`: one example of each of the core's 39 aspects and of
  each mixin and profile. Tests: `tests/model/riverside-business-case.test.yaml` (21) and `tests/schema/mixins-profiles.test.yaml` (6), run by
  `tools/check-all.sh`.
- Register entries A38 to A40.

### Changed

- Each concern has an abstract root (`DeliveryElement`, `InterestElement`) and its aspects derive from it; where an aspect is a kind of its
  concern the concern also has a concrete class (`Delivery`, `Interest`): a Stage or Project is a Delivery, a Risk is not (A13). Policy needs only the concrete `Policy` (all its aspects are kinds of it); Operations and Control have only
  their roots. Interest, Policy, Delivery, Operations and Control are converted; Planning & Investment and Evidence & Research are to follow.
- Renamed: the Delivery aspect Phase is Stage; GovernanceControl is Control (`ControlElement`, `control.schema.yaml`); ResourcesOperations is Operations
  (`OperationsElement`, `operations.schema.yaml`).
- The tests are condensed from 48 to 27, around the new structure: the core's 17 schema tests became 7, the mixin and profile tests 6 became 3, the
  Riverside world's 21 became 14, and the core sample's 4 became 3. Facts the check already enforces (a required `name`, a required `option`) are no longer
  tested twice.

### Fixed

- `Interest` extended `Element` instead of `InterestElement`; the core test `concern-roots` caught it.

### Found

- Gulliver 0.11.0's SPARQL engine evaluates a chain of the same-precedence operators from the right: `10 - 3 - 2` gives 9 (not 5) and `20 / 4 / 5` gives 25 (not 1).
  The tests parenthesise.

## [0.2.0] - 2026-10-27

The minimal model: the core schema is built, and the design's open questions are decided.

### Added

- The core schema, `phase`, in `schemas/phase/` (eight part-files): `Element`, the seven concerns and the 39 aspects, each
  with a description.
- Tests for the core: `tests/schema/core.test.yaml` (17 tests: structure, descriptions, the catalogue, and the decisions about
  it) and `tests/model/core-sample.test.yaml` (4 tests on a sample model). A sample model, `models/core-sample.model.yaml`,
  written in the core alone.
- A fourth mixin in the design, `Time` (`phase-time`), applied where useful: it adds `timeframe` (Historical, Current, Near, Medium, Future).

### Changed

- Decisions folded into the design: Cost, Benefit and Option stay plain aspects, filled in from scenarios; a design and its
  actual or simulation are separate classes related by reference, not inheritance; Procedure replaces Process and Intervention as
  the tier value; there is no Epoch; "Model" is not a general naming convention (`ModelContract` is a commercial term); a module
  that extends the core shares its namespace and an independent sector module may use its own; subclass-inclusive queries are
  ordinary queries; which scenario comes first is not yet decided. All open questions are resolved.
- `namespace_base` is now `https://humphries.tech/phase`, so models get `https://humphries.tech/phase/model/<id>#`.
- `tools/check-all.sh` runs the new tests.

### Removed

- The hello-world schema, model and test, which the core replaces.

## [0.1.0] - 2026-10-27

First version: a design draft, with the tooling around it. Nothing in the design is built yet.

### Added

- The design, in `design/`: modularity, namespaces and ids; the core (seven concerns and their aspects); mixins and
  profiles; testing; the staged plan; versioning; and a register of every assumption and open question.
- A hello-world schema (`phase-hello`), model and test file, to prove the toolchain end to end. They are placeholders for the
  real core (stage 0).
- Semantic versioning from 0.1.0: `VERSION`, this changelog, and `tools/check-version.sh`.
- `tools/check-all.sh` (checks every schema and model, runs the tests, checks the version and the register) and
  `tools/assumptions.sh` (lists the register by status, and checks its references).

Requires Gulliver 0.11.0 or later, for `gulliver test`.

[0.13.0]: https://github.com/homephree/phase/compare/v0.12.0...v0.13.0
[0.12.0]: https://github.com/homephree/phase/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/homephree/phase/compare/v0.10.1...v0.11.0
[0.10.1]: https://github.com/homephree/phase/compare/v0.10.0...v0.10.1
[0.10.0]: https://github.com/homephree/phase/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/homephree/phase/compare/v0.8.1...v0.9.0
[0.8.1]: https://github.com/homephree/phase/releases/tag/v0.8.1
