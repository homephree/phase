# The Green Book business case in PHASe

HM Treasury's Green Book (2026 edition) is the UK government's guidance on appraisal, and its business case guidance sets out the Five Case Model (Table 2). This file is the design of
the business case profile (`schemas/profiles/phase-business-case.schema.yaml`).

## The filter (A50)

The intent is not to re-create a business case, or to approve one. It is to extract what bears on the architecture of the whole system, so the options that were applied to it can be understood
and tracked through delivery. A thing earns a place only if it is a core architectural concept and either changes or constrains the architecture or is tracked through delivery.

| In the case | Architecture question it answers | Kept |
|---|---|---|
| Option, preferred option, approving decision | What alternatives were there, what was chosen, by whom? | yes |
| Needs, objectives, outcomes | Which part of the architecture is accountable for which result? | yes |
| Benefits and costs | What does the chosen option bring and cost? | yes, as the preferred option's own (`yields`, `incurs`): a case does not list them again |
| Budgets | Which budget do the preferred option's costs fall in? | yes |
| Conditions that limit (funding, contract expiry, dependencies) | What limits the architecture? | yes |
| Risks, contingencies, mitigations | What threatens delivery, and what covers it? | yes |
| Owners, controls, milestones | Who is accountable, through what gates? | yes |
| What is sourced, bought or built | Which components come from where? | yes |
| Case for change, discount rate, NPV, optimism bias, procurement scoring, charging mechanism | none | no (they stay in the document) |

## The shape (A52)

The business case points down. `BusinessCase` names its document, its stage, what it is for (a programme or a project), its approving decisions, and its five cases; a case names the core
elements it is about. Nothing points back up: which case a thing is in is a query.

| Element | Points at |
|---|---|
| `BusinessCase` | `document`, `stage`, `programme` or `project`, `approvals` (Decision), and its five cases |
| `StrategicCase` | `needs` (Need), `objectives` (Objective, e.g. `BusinessCaseObjective`), `outcomes` (Outcome) |
| `EconomicCase` | `options`, `preferredOption` (Option), `conditions` (Condition), `appraisal` (words) |
| `CommercialCase` | `strategies` (Strategy, e.g. `SourcingStrategy`), `sources` (System), `risks` (Risk) |
| `FinancialCase` | `budgets` (Condition, e.g. the finance profile's `Budget`) |
| `ManagementCase` | `owners` (Owner), `controls` (Control), `milestones` (Milestone), `risks` (Risk) |

A Strategic Outline Case has the strategic and economic cases; the Outline and Full Business Cases have all five. The references that join the things listed are the core's (`hasOption`, `incurs`, `yields`,
`hasOutcome`, `mitigatedBy`, ...); the tests check that the lists and the references agree.

**Nothing said twice [A66].** Up to 0.11.0 the economic case listed the benefits and the financial case the costs, and two tests existed only to keep each list equal to what the
preferred option yields and incurs. The lists are gone. The benefits of a case are those its preferred option `yields`, and the costs to be funded are those it `incurs`: a query
follows `preferredOption`. `BusinessCaseObjective` says whether it is stated as an outcome or an output (`statedAs`) and may name the `service` through which it is met.

## Simple on purpose

A tight summary, not a drafting tool: the theory of change, the inputs and the plans left at 0.7.0, and the cases point only at core classes, so the profile depends on no other. The appraisal is words. Figures are the finance profile's (A53).

## Example

`examples/business-case/` is the Full Business Case of the Brackenshire joint care programme ([its page](../examples/business-case/README.md)). It imports the core, commercial, finance and
workforce examples and points at what they already say, so what it adds is small: the case and its five parts, a SMART objective, the approval, and one delivery risk with its control.
`tests/model/business-case.test.yaml` holds what must agree across its five cases, and `examples/business-case/business-case.test.yaml` asks what is to be funded and from which budget.
