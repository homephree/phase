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

| Profile | For | Classes (and what each extends) |
|---|---|---|
| `phase-policy-lab` | executive | `PolicyLever`, `Pilot` (Intervention); `UnintendedConsequence` (Outcome) |
| `phase-business-case` | executive | `BusinessCase` and its five cases (Element); `BusinessCaseObjective` (Objective). A tight summary, not a drafting tool ([08](08-green-book.md)) |
| `phase-digital` | digital, data, technology, information governance, cyber | `DigitalService` (Service); `Application`, `ApplicationActual`, `Platform` (System); `Dataset` (Element); `CyberRisk` (Risk); `SecurityControl` (Control); the relationship `dataFlow` |
| `phase-finance` | finance | `CostLine`, `Contingency` (Cost); `FinancialBenefit` (Benefit); `Budget` (Constraint); `Asset` (Element) |
| `phase-commercial` | commercial | `SourcingStrategy` (Strategy); `Procurement` (Project); `Supplier`, `Contract` (Element) |
| `phase-clinical` | clinical | `CarePathway`, `CarePathwayActual` (Process); `ClinicalService`, `DiagnosticService` (Service); `PatientCohort` (Population); `ClinicalGuideline` (Standard); `ClinicalHazard` (Risk) |
| `phase-research` | research | `Study` (Project); `Hypothesis` (Claim); `Finding` (Evidence) |
| `phase-workforce` | workforce and organisation | `Organisation` (Owner); `StaffGroup`, `Role`, `Post` (Staff) |
| `phase-population-health` | population health | `Segment` (Population); `Inequality` (Problem); `Prevention` (Intervention); `PopulationMeasure` (Measure) |
| `phase-portfolio` | portfolio and delivery | `Portfolio`, `Method`, `Requirement` (Element); `Stage` (Project); `Gateway` (Milestone) |
| `phase-estates` | estates and infrastructure | `Site`, `Facility` (Element); `CapitalScheme` (Project); `BacklogMaintenance` (Cost) |

Each profile imports the core and the mixins it applies, and no other profile, so any set of them can be used together. A class
name is PHASe-wide (the modules share a namespace), so a profile cannot redeclare another's class.

## Examples

`examples/core/` uses every class and property of the core, and `examples/<profile>/` every class and property of one profile, in as few
elements as will do. Everything in them is made up. `tests/model/coverage.test.yaml` holds each to that.

## Not built

Sector profiles (`phase-health` and others) and composites of sector and function, with their aliases [A27]. Nothing has needed
them yet.
