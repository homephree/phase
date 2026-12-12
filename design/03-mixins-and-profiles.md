# 03 — Mixins and profiles

The core is the executive model ([02](02-core.md)). A **profile** lets a specialist say more; a **mixin** gives every profile the same
few modelling constructs, used with discipline.

## Mixins

A mixin is an abstract class in its own module [A19]. A profile's class lists it as a parent, and nothing is typed as it. The core
applies none.

| Mixin | The question it answers | Adds |
|---|---|---|
| `Abstraction` | Is this a **design**? At what level? | `abstraction` (Conceptual, Logical, Physical; required), `realises` |
| `Actual` | Is this an **inventory** of actual things? | `conformsTo`, the design it is an instance of |
| `Time` | Is this a **record** or a **forecast**? | `basis` (Record, Forecast; required), `timeframe` (Historical, Current, Near, Medium, Future) |

The discipline, each line held by a test (`tests/schema/profiles.test.yaml`, `tests/model/any-model.test.yaml`):

- **Design or inventory, never both** [A21]. A design and an actual are two classes and two elements: `Application` and
  `ApplicationActual`, `Role` and `Post`, `CarePathway` and `CarePathwayActual`. An actual points at its design with `conformsTo`,
  and the two share a core class.
- **Every figure says record or forecast** [A59]. A class that carries a number applies `Time`, so its `basis` is required. A
  design is neither, so no class applies both `Abstraction` and `Time`.

A `Simulation` mixin, for runs of a model (Monte Carlo variations from which forecasts are derived or models ruled out), is
intended and not built: Gulliver does not yet cover running simulations.

## Profiles

A profile adds what a specialist needs to judge a strategic prospect: crisp and strategic, not a practitioner's working detail.

- **By derivation** [A25]. A profile class extends the core class it is a kind of, and only when it is one. A class with no core
  parent extends `Element`.
- **Its own concern** [A13]. Each profile declares a package, so its classes can be drawn and queried together; a derived class is
  also in its core parent's concern. A planner's query for every Risk finds a `CyberRisk` and a `ClinicalHazard` without knowing
  which profiles are loaded.
- **Typed values live here** [A53]. Decimals, dates and enumerations are profile properties.
- **Owned references; a relationship type only for a link with properties** [A57].
- **One name, one meaning** [A9]. See below.
- **A class earns its place** [A66]. See below.

| Profile | For | Classes (and what each extends) |
|---|---|---|
| `phase-policy-lab` | executive | `PolicyLever`, `Pilot` (Intervention); `UnintendedConsequence` (Outcome) |
| `phase-business-case` | executive | `BusinessCase` and its five cases (Element); `BusinessCaseObjective` (Objective). A tight summary, not a drafting tool ([08](08-green-book.md)) |
| `phase-digital` | digital, data, technology, information governance, cyber | `DigitalService` (Service); `Application`, `ApplicationActual` (System); `Dataset` (Element); `CyberRisk` (Risk); `SecurityControl` (Control); the relationship `dataFlow` |
| `phase-finance` | finance | `CostLine`, `Contingency` (Cost); `FinancialBenefit` (Benefit); `Budget` (Condition); `Asset` (Element) |
| `phase-commercial` | commercial | `SourcingStrategy` (Strategy); `Procurement` (Project); `Supplier`, `Contract` (Element) |
| `phase-clinical` | clinical | `CarePathway`, `CarePathwayActual` (Process); `ClinicalService` (Service); `ClinicalGuideline` (Standard); `ClinicalHazard` (Risk) |
| `phase-research` | research | `Study` (Project); `Finding` (Evidence) |
| `phase-workforce` | workforce and organisation | `Organisation` (Owner); `Role`, `Post` (Staff) |
| `phase-population-health` | population health | `Segment` (Population); `Inequality` (Condition); `Prevention` (Intervention); `PopulationMeasure` (Measure) |
| `phase-portfolio` | portfolio and delivery | `Portfolio`, `Stage` (Element); `Gateway` (Milestone) |
| `phase-estates` | estates and infrastructure | `Site`, `Facility` (Element); `CapitalScheme` (Project); `BacklogMaintenance` (Cost) |

Each profile imports the core and the mixins it applies, and no other profile, so any set of them can be used together. A class
name is PHASe-wide (the modules share a namespace), so a profile cannot redeclare another's class.

## One name, one meaning

A property name has one meaning and one range wherever it is declared: in the core, a mixin or any profile [A9]. Every module
shares one namespace, so two declarations of one name are one property, and Gulliver does not warn when their ranges differ. Two
checks hold the rule, both needing every module loaded at once:

- `tests/schema/all-modules.test.yaml` fails if a name is declared with two ranges: two classes, two kinds of value, or two
  lists of values. It runs against the model that imports every example, which names every module.
- `tools/check.py` fails if a list of values shares a name with a class or with another list. A range written `Condition` must
  mean one thing; Gulliver's graph does not carry the name of a list, so this is read from the schema files.

Eight names broke the rule up to 0.11.0, and one list shared a name with a core class [A66]:

| Was | Now |
|---|---|
| `delivers` on `Project`, to a System (and on `Programme`, to an Intervention) | `Project.introduces`; `Programme.delivers` is unchanged |
| `realisedBy` on `BusinessCaseObjective`, to a Service (the core's is to a System) | `service` |
| `basis` on `BusinessCaseObjective`, Outcome or Output (the Time mixin's is Record or Forecast) | `statedAs` |
| `changes` on `CapitalScheme`, to a Facility (the core's is to a Condition) | `facilities` |
| `partOf` on `ApplicationActual`, to a System (workforce's is to an Organisation) | `componentOf` |
| `within` on `Post`, to an Organisation (population health's is to a Population) | `organisation` |
| `supplier` on `ApplicationActual`, as text (commercial's is to a Supplier) | removed: a contract says who supplies |
| `tests` on `Study`, to a Hypothesis (policy lab's is to a Claim) | to a Claim: `Hypothesis` is removed |
| the estates list of values `Condition` (the core has a class `Condition`) | `PhysicalCondition` |

## A class earns its place

A profile is crisp when every class in it says something a specialist needs and nothing else already says [A66].

- **A class that adds only a name** (no value, no reference, no mixin) is kept only where the name says what nothing else can.
  There are three, and a test lists them so that a fourth needs a reason: `ClinicalHazard` (which risks are a clinical safety
  officer's), `UnintendedConsequence` (the core's `leadsTo` does not say whether an outcome was intended) and `Supplier` (a contract
  must say who supplies, and a supplier is not an owner). Removed after 0.11.0, each because a reference already says it:
  `DiagnosticService`, `PatientCohort` (`CarePathway.cohort` points at a Population), `Hypothesis` (`Study.tests` points at a Claim),
  `StaffGroup` (`Role.group` points at Staff) and `Method`.
- **Strategic, not an inventory.** The digital profile lost `Platform`, `hostedOn` and the application's `supplier`: where an
  application runs is one value on it (`hosting`). The portfolio profile lost `Requirement` and `Method`, which are a delivery
  team's working detail.
- **A kind of the right thing.** `Stage` was a kind of `Project`, so a count of projects counted every stage as well. It now
  extends `Element`.
- **Nothing said twice.** The business case's economic case listed the benefits and its financial case the costs, and tests
  existed only to keep each list equal to what the preferred option yields and incurs. The lists are gone: the benefits and costs
  of a case are its preferred option's ([08](08-green-book.md)).

Two things are left as they are. A finance class carries a figure twice, as the core's `amount` (the words an executive reads,
"£80,000 a year") and the profile's `value` (the number for a year): they answer different readers, and nothing checks that they
agree. And the Time mixin's `timeframe` (Near, Medium, Future) is relative to today, so it goes stale as time passes: whether it
should be a date range is open.

## Examples

The examples tell one made-up story, the Brackenshire joint care programme [A65]. `examples/core/` tells it as an executive would,
in the core alone, using every class and property of the core. Each `examples/<profile>/` tells it as one specialist sees it: the
model imports the core example, adds only what that specialist adds (using every class and property of its profile, in as few
elements as will do), and points at the core's elements where it means the same thing. A fact about a core element, such as the
year's figure for a cost the preferred option incurs, is written as a link. An example may also import another profile's example:
the business case points at the commercial example's sourcing strategy and the finance example's budget.

`examples/brackenshire.model.yaml` imports them all and adds nothing, so a question can cross from one specialist's view to
another's, and the whole-scheme tests have a model that names every module.

Each example has a page, `README.md`, generated from the model and its test file: its picture, the questions it answers with the
answers the model gives, and its elements. `examples/README.md` tells the story and shows how the examples build on each other.
`tests/model/coverage.test.yaml` holds each example to using every class and property of what it exemplifies.

## Not built

Sector profiles (`phase-health` and others) and composites of sector and function, with their aliases [A27]. Nothing has needed
them yet.
