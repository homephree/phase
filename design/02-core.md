# 02 — The core

The core, `phase`, is the executive model: what a board or a director general would name on a one-page picture of a plan. It is
small on purpose. A class is in the core only if an executive would name it [A56]; everything a specialist adds is a profile
([03](03-mixins-and-profiles.md)).

Three rules keep it tight.

1. **Few classes** [A56]. 29 classes under seven concerns, each extending `Element`. The core is flat: two classes are a kind
   of another, `Strategy` of `Intervention` and `Problem` of `Condition` [A64]. `Condition` replaced `Constraint` at 0.9.0 [A63]. A concern is a package, not a class [A13].
2. **Links are owned references** [A57]. A link is a property of the class it is a fact about (`Programme.hasOption`,
   `Risk.mitigatedBy`), filled from a model's `references:`. The core has no relationship types. A relationship type is kept for a
   link that has properties of its own, and so far only a profile has one (`dataFlow`, in digital). A reference name means one
   thing wherever it is used: `ownedBy` is always to an `Owner`, `incurs` always to a `Cost`. That holds across the core, the mixins
   and the profiles, and a test holds it [A9].
3. **Text only** [A53, A58]. Every element has a `name` and may have a `description`. Beyond those the core has eight properties,
   all text, each where an executive would ask for the value. Numbers, dates and enumerations belong to profiles, because each
   use wants its own kind.

## The classes

| Concern | Class | What it is | Text properties | Owns (references) |
|---|---|---|---|---|
| Interest | `Population` | A group of people whose needs a plan serves. | | `needs` → Need |
| | `Need` | Something a population requires or wants. | | |
| Policy | `Policy` | A stated intent or mandate of government or of a body. | | `sets` → Objective |
| | `Objective` | A specific result a policy sets out to achieve. | | `addresses` → Need |
| | `Problem` | A condition that stands in the way of an objective. A Condition, so it can also limit an option or be what an option sets out to change. | | `hinders` → Objective |
| | `Intervention` | A change made to achieve an objective. | | `achieves` → Objective, `remediates` → Problem, `leadsTo` → Outcome, `incurs` → Cost |
| | `Strategy` | The standing approach to achieving objectives, whichever way it is carried out. An Intervention. | | (inherited) |
| Planning and Investment | `Programme` | A coordinated set of projects that together deliver change. | | `hasProject`, `delivers` → Intervention, `hasOutcome`, `hasMilestone`, `hasOption`, `dependsOn` → Programme, `addresses`, `limitedBy` → Condition, `incurs`, `ownedBy` |
| | `Option` | A candidate way of carrying out a programme or project, appraised against the others. Not the approach itself, which is a strategy. | `status` | `incurs`, `yields` → Benefit, `uses` → Capability, `limitedBy`, `favouredBy`, `changes` → Condition |
| | `Outcome` | A change that results from an intervention or from delivery. | | `leadsTo` → Outcome, `yields` → Benefit |
| | `Benefit` | A gain that results from a change. | `amount` | |
| | `Cost` | What is spent or foregone. | `amount` | |
| | `Capability` | The ability to do something. It links an investment to the services that go on needing it. | | `realisedBy` → System, `incurs` |
| | `Condition` | A fact about the setting that bears on what can be done. It may help one option and hinder another: the link says which. | | |
| | `Milestone` | A point at which progress is assessed. | `date` | |
| Delivery | `Project` | A bounded piece of work that produces an output. | | `produces` → Output, `introduces` → System, `hasMilestone`, `hasOption`, `incurs`, `ownedBy` |
| | `Output` | What a project produces. | | `compliesWith` → Standard |
| Operations | `Service` | Something provided to a population on agreed terms. | | `serves` → Population, `realisedBy` → System, `requires` → Capability, `addresses`, `incurs`, `ownedBy`, `compliesWith` |
| | `Process` | A repeatable sequence of operational activity. | | `implements` → Service, `performedBy` → Staff, `compliesWith` |
| | `System` | An operated assembly that provides a service. | | `replaces` → System, `operatedBy` → Staff, `incurs`, `ownedBy`, `compliesWith` |
| | `Staff` | The people who deliver and operate. | | |
| Control | `Decision` | A choice that was made. | `date` | `decidesOn` → any element, `informedBy` → a Measure or Evidence, `ownedBy` |
| | `Risk` | Something uncertain that may harm what is intended. | `likelihood`, `impact` | `threatens`, `mitigatedBy` → Control, `ownedBy` |
| | `Control` | A safeguard or check: it reduces a risk, or makes sure a decision or a standard is followed. | | `enforces` → a Decision or Standard |
| | `Owner` | The person or body accountable. | | |
| | `Standard` | A rule or specification that must be met. | | `ownedBy` |
| | `Measure` | A defined way of quantifying how well something is met. | `target` | `tracks` |
| Evidence and Research | `Claim` | A statement asserted to be true. | | |
| | `Evidence` | What supports or contradicts a claim. | | `supports` → Claim, `contradicts` → Claim |

Any element may also be `evidencedBy` a Claim: the claim it rests on.

A reference has one range, so the three that may point at several kinds (`threatens`, `tracks`, `informedBy`) have the range
`Element`, and the kinds they may point at are held by tests that run on every model (`tests/model/any-model.test.yaml`).

## One name, one meaning

`Programme.delivers` points at an intervention, so a project does not also `deliver` a system: it `introduces` one. Up to 0.11.0 both were
`delivers`, with two ranges, against [A9]. The rule and its test are in [03](03-mixins-and-profiles.md#one-name-one-meaning).

## The thread

The references join the concerns into one story, which `examples/core/` tells in a single connected model and asks in one
query: a population **needs** something; an objective **addresses** the need; a strategy **achieves** the objective; a programme
**delivers** the strategy, **has options** and **has projects**; a project **introduces** a system and is **owned by** an owner; a
service is **realised by** the system and **serves** the population; a risk **threatens** the service and is **mitigated by** a
control; a decision **decides on** the option, **informed by** a measure and evidence.

## What left the core at 0.7.0

Merged: `Consequence` into `Outcome`; `Preference` into `Need`; `Quality` into `Measure`; `User` into `Population`. Cut: `Interest`
and `Delivery` (abstract parents), `Authority`. Moved to profiles: `Asset` and `Contingency` (finance); `Stage`, `Method` and
`Requirement` (portfolio; `Method` and `Requirement` were later dropped from it [A66]); `Component` and `Incident` (digital and
clinical have their own kinds); `Result` (research, as `Finding`). The links module is folded in: its ten relationships are owned references on the classes they are facts about.

## Open

- Whether `Owner` should become an organisation with ownership as a reference to it. For now an `Organisation` is a kind of Owner in
  the workforce profile.
- Whether a system should be made of systems in the core. For now the digital profile's `componentOf` says it.
