# PHASe design

PHASe, the Public Health Architecture Scheme, is a modelling scheme for strategic planning in the health space. It is
a set of small, composable [Gulliver](https://github.com/homephree/gulliver) schemas: a core that says what kinds of
thing there are, and optional modules that say what state a thing is in and how it is specialised for a sector, a
function or a layer of the system.

**Status:** version 0.12.0, a design draft. The core is built as a small executive model, with three mixins and eleven profiles, and one made-up story told by an example for the core and one for each profile. Sector profiles, composites and the Simulation mixin do not exist yet. The design will change as examples test it (see [05-plan.md](05-plan.md)).

## The idea

A simple composable architecture. A **core** defines the aspects of planning (Objective, Programme, Cost, System and so on),
grouped under seven concerns: the executive model, few classes and text only. **Mixins** add state to a class: whether it is a design or an actual individual, whether it is
simulated, and when it applies. **Profiles** specialise the core by adding subclasses, for a sector (Health), a function (Digital) or a layer
of the system (Application, Data). A **model** chooses what applies to it by naming the modules it uses.

```
   core        phase                      what kinds of thing there are
     |
     |-- mixins      Abstraction, Actual, Simulation      what state a thing is in
     |
     |-- profiles    tier  function  sector               what kind of thing it is, specialised
     |
     `-- composites  sector + function (+ tier)           a combined class, usually with its own short name

   model    names the modules it uses in its `schemas:` header
```

Three ideas organise everything.

1. **Kind goes in the class; state goes in a mixin.** "Health", "Digital" and "Data" say what sort of thing something is, so a
   profile adds a subclass. "Design", "actual" and "simulated" say what state it is in, so a mixin adds them.
2. **A core class stands alone.** A Problem in the core is used as it is. A profile extends a core class only for something
   that is a kind of it.
3. **Planners read the core; detail is additional.** A query for every Outcome finds a plain Outcome and any sector's
   specialised outcome beneath it. Planners never need to know which profiles are loaded.

### An example that runs through these documents

An emergency department (ED) is a **Service**.
The design of an ED (what an ED of this kind is, with a capacity range) is one element. The ED at one named hospital
(with a specific capacity) is another, an **actual** that records which design it conforms to. A health profile can call the
combination of sector, layer and state by a short name of its own, such as *ClinicalApplicationActual*.
A policy that applies to it needs none of this.

## How to read the design

| document | what it explains |
|---|---|
| [01-modularity.md](01-modularity.md) | the modules, how a model chooses them, namespaces, naming and ids, and what Gulliver does with them |
| [02-core.md](02-core.md) | the core: the executive model, its 29 classes, references and text properties |
| [03-mixins-and-profiles.md](03-mixins-and-profiles.md) | the mixins and their discipline, and the eleven profiles |
| [04-testing.md](04-testing.md) | how the design is tested with `gulliver test` |
| [05-plan.md](05-plan.md) | the stages by which the design is built, scenario by scenario |
| [06-versioning.md](06-versioning.md) | how PHASe is versioned |
| [07-register.md](07-register.md) | every assumption and open question, with its status |
| [08-green-book.md](08-green-book.md) | the Green Book business case in PHASe: each concept mapped to the core, and what was added |

Read them in order. Each ends with the questions it leaves open.

## How the design is built

Scenarios come first. A scenario is a situation told in prose, with the questions to be answered about it. It is written
out as a model and as tests; the schema is then extended by the least needed to make the tests pass. So a property or
reference appears in the core only when a scenario test needs it, and the language grows to meet the scenarios and no further.

## Conventions

- A bracketed id such as **[A5]** or **[O7]** refers to an entry in [the register](07-register.md): **A** is an assumption
  or decision, **O** an open question. The text states the current design; the register says how settled each point is.
- **Status words** in the register: *agreed* (decided), *assumed* (the working design, open to change), *open* (a question
  not yet decided), *resolved*, *deferred*, *withdrawn*.
- `python tools/assumptions.py` prints the register's entries by status.

## Glossary

- **Aspect**: a kind of thing under a concern (Objective, Programme, System, Risk). The core's real classes.
- **Concern**: one of seven groupings of aspects: Interest, Policy, Planning & Investment, Delivery, Operations,
  Control, Evidence & Research.
- **Core**: the module `phase`, which holds the concerns and aspects.
- **Module**: one Gulliver schema (one id): the core, a mixin or a profile.
- **Mixin**: an abstract class in its own module that adds state to a concrete class that extends it: `Abstraction`,
  `Actual`, `Simulation`, `Time`.
- **Profile**: a module that imports the core, and perhaps other modules, and adds subclasses for a sector, a function
  or a tier.
- **Reference**: a link from one element to another, owned by the class it is a fact about.
- **Sector** and **function**: the part of public life (Health, Policing) and the discipline (Digital, Commercial) a
  profile serves.
- **Composite**: a profile that combines a sector, a function and often a tier, and declares combined classes.
- **Stereotype**: a profile's subclass of a core class.
- **Alias**: the short name a profile gives a stereotype. The class name is the alias.
- **Actual** and **design**: an actual is an individual (one named hospital's ED); a design is a description of a kind
  (what an ED is). They are separate elements.
- **Selector**: the `schemas:` list in a model's header, which says which modules apply to that model.
- **Scenario**, **world**, **test**: a scenario is a situation in prose; a world is the scenario written as a model;
  a test is a query with its expected answer, run with `gulliver test`.
