# 05 — The plan: building the design, scenario by scenario

The aim is a comprehensive set of scenarios and a language that meets all of them. The core starts nearly empty [A18]: a
relationship, a property or a profile enters only when a scenario test needs it. This document says in what order.

## Where it stands (0.7.0)

The core was tightened into an executive model at 0.7.0 (A56 to A59): 29 classes, owned references in place of relationship types, eight text properties, and eleven profiles built by derivation.
At 0.8.0 the examples were replaced by de minimis ones, one for the core and one per profile, all made up, and the repository was prepared to be public.
After 0.11.0 the examples were rewritten as one made-up story, each profile's example importing the core's, each with a question it answers and a generated page (A65); the property names with two meanings were fixed and the profiles trimmed (A66).
The stages below are the history of how it got here; their class, module, file and tool names are those of the time.

## The loop

Work is in **stages**, numbered from 0. ("Stage" because *phase* is already an aspect in Delivery, and Gulliver numbers its
own phases.) Every stage runs the same loop [A35]:

1. write or compile the scenarios (`design/problems_solved/`, then a world and a test file);
2. run the tests;
3. add the least schema that makes them pass, and record each addition against the test that needed it;
4. review the assumptions the stage touched, and mark them agreed or change them.

## Stage 0 — Skeleton (done, version 0.2.0)

- **Built:** the core, `phase`, in `schemas/phase/` (eight part-files): `Element`, the seven concerns and their aspects, each with a
  description. A sample model written in it, `examples/core-sample/core-sample.model.yaml`. The hello placeholders are gone.
- **Tests:** S1 (every class extends Element and has exactly one concern, its package), S2 (every class described), the seven concerns,
  the catalogue (which pins Risk in Delivery only, no `Version` aspect, Process in operations only) and which aspects are kinds of
  their concern; and M1 and M6 on the sample (a class like Law stands alone).
- **Exit:** `tools/check-all.sh` is green.

## Stage 1 — The first scenarios and the first relationships

**Begun.** Seven scenarios, one per concern, written for the core alone with its intra-concern relationships (`design/problems_solved/`, A41, A42), and the Riverside business case (`design/problems_solved/riverside-business-case.md`), which combines the two below: a
trust replaces its electronic patient record, with three options appraised over 2027 to 2031. The first relationships it needed
live in profiles, not the core [A40]. Still to come: exchanges, data and standards, and risk.

Two scenarios, chosen because they pull on different parts of the core.

1. **Riverside**: one trust changes its electronic patient record. It involves components, systems and services, a project
   that retires one component and introduces another, and exchanges between them. It will show which relationships the
   Operations and Delivery aspects need, and where data and standards belong.
2. **A planning scenario with options**: a programme with three options, one of them do-nothing, each with costs and benefits
   over time. It drives `Programme`, `Option`, `Cost`, `Benefit`, `Outcome` and `Risk`, which stay plain until it needs more. The Green
   Book is a source for the scenario, not a precondition [O4].

- **Build:** only the relationships the failing tests name ([A14] lists those expected).
- **Exit:** both scenarios' tests pass, or are expected failures with a stated reason.

## Stage 2 — Component, the tiers and the first mixins

**Begun.** `phase-abstraction` and `phase-actual` are built, with `phase-time` and the tiers (now in `phase-digital`, A43), and exercised by the Riverside business case
(a deployed EPR and its design). Not yet: the ED scenario, and the schema tests S4, S5, S7 and S8.

- **Scenario:** an ED, as a design and as an actual at a named hospital, with people, procedures and the technology that
  supports them.
- **Build:** `phase-abstraction`, `phase-actual`, and the tiers (kept light).
- **Tests:** M1 to M5, and the schema tests S3 to S8.
- **Exit:** the same core-level tests pass on models that name different sets of profiles.

## Stage 3 — Function and sector; composites and aliases

**Begun.** Two function profiles are built, `phase-digital` and `phase-strategic-planning` [A38, A43], with `phase-links` for the relationships
between concerns [A44]. `phase-commercial`, `phase-financial` and `phase-strategic-management` are placeholders. Not yet: `phase-health` or
any composite, so no aliases yet.

- **Scenarios:** a digital health service (to give `ClinicalApplicationActual`) and a commercial one (to give `Contract` and
  `ModelContract`), in two sectors that reuse one function profile.
- **Build:** `phase-digital`, `phase-commercial`, `phase-health` and the composites.
- **Exit:** two sectors reuse a function profile unchanged, and only the names differ.

## Stage 4 — Time, simulation and measures

**Begun.** The `Time` mixin is built (`phase-time`) and used to separate legacy from new components. Not yet: `phase-simulation`, or measures.

- **Scenarios:** a baseline and a target as change sets; a simulated ED under projected load; measures taken against an actual.
- **Build:** `phase-time`, `phase-simulation`, and a model for measures [O6].
- **Exit:** elements carry a time frame, and a plan's alternatives are change sets rather than copies.

## Stage 5 — When Gulliver moves

| Gulliver | what to revisit |
|---|---|
| Roadmap 17, qualified property keys | the shared namespace (A5, A7) |
| Roadmap 18, several types per element | the combined classes (A29) |

## The scenario inventory

The aim needs more scenarios than the two above. A first list, one candidate per concern, to be corrected:

| concern | a candidate scenario |
|---|---|
| Interest | a population's need and preference for a service, and who speaks for them |
| Policy | a change in law and its consequences for a running programme |
| Planning & Investment | options appraisal for a programme (stage 1) |
| Delivery | a project with phases, a method and a risk register, delivering a component |
| Operations | an incident on a system, traced to the services and components affected (Riverside, stage 1) |
| Control | a decision, its owner and the standard it must meet, and the measure of quality |
| Evidence & Research | a claim supported by evidence, with a result |

## Open questions

None at present. Which scenario comes first is not decided [O13]; the minimal core came first.
