# 01 — Modules, namespaces and ids

PHASe is divided into **modules**. Each module is one Gulliver schema, with its own id, and a model loads only the modules
it names. This document says what the modules are, how they depend on one another, and how they are named.

## The modules

An arrow means "imports". The core imports nothing.

```
phase                         core: the executive model, seven concerns
  ^
  |-- phase-abstraction       mixin: a design, at a level (Conceptual | Logical | Physical)
  |-- phase-actual            mixin: an inventory of actual things, each conforming to a design
  |-- phase-time              mixin: a record or a forecast, and when it applies
  |      ^
  |-- phase-policy-lab        profile (executive)
  |-- phase-business-case     profile (executive)
  |-- phase-digital           profile (specialist): digital, data, technology, information governance, cyber
  |-- phase-finance           profile (specialist)
  |-- phase-commercial        profile (specialist)
  |-- phase-clinical          profile (specialist)
  |-- phase-research          profile (specialist)
  |-- phase-workforce         profile (specialist): workforce and organisation
  |-- phase-population-health profile (specialist)
  |-- phase-portfolio         profile (specialist): portfolio and delivery
  `-- phase-estates           profile (specialist): estates and infrastructure
```

What each adds is in [02](02-core.md) and [03](03-mixins-and-profiles.md). A `phase-simulation` mixin, sector profiles and composites are intended and not built.

Every module, including each mixin, is a separate schema id, so a model loads only what it uses and a mixin that is applied
nowhere costs nothing [A1]. The core contains no mixin.

### Import rules

Imports form a directed acyclic graph with the core at the root [A3]:

- the core imports nothing;
- a mixin imports only the core;
- a profile imports the core and the mixins it applies, and no other profile;
- a composite sits above the modules it combines;
- no profile imports a sibling sector or function, except a composite.

This keeps what a profile depends on visible, and stops two sectors depending on each other.

## How a model chooses modules

A model's header names the modules that apply, each under a label of its own choosing. Exactly one entry is `default`, and
a bare `type:` resolves under it.

```yaml
id: brackenshire-digital
schemas: [default:@phase, digital:@phase-digital, actual:@phase-actual, time:@phase-time]
```

Naming a module gives the model its label for that vocabulary and loads it. A model must name every schema whose types it
writes (`type: digital:ApplicationActual`). A module the model does not name does not exist for it; using one of its types
is a check error ("undeclared type"). The `schemas:` list is therefore the **selector**: no separate construct is needed.

Recommended labels, so that examples read alike [A11]: `default` for `phase`; `abstraction`, `actual`, `sim`, `time` for the
mixins; `links` for the links; `health`, `digital`, `commercial`, `financial`, `splan`, `smgmt`, `orgdesign`, `clinical` for the profiles; `hd` for `phase-health-digital`. Nothing enforces them.

## Where the files live

```
schemas/                      the PHASe vocabulary
  core/                       the core: element.schema.yaml and one part-file per concern, all `id: phase`
  mixins/                     phase-abstraction, phase-actual, phase-time
  profiles/                   the eleven profiles
viewpoints/                   a viewpoint per concern, for drawing a model one concern at a time
views/                        the views of the schema (overview, concerns/, profiles/), generated as Markdown by tools/gen_views.py
examples/                     one made-up story: a model for the core and one per profile that imports it, each with its questions and its page
tests/                        tests of the schema (schema/) and of any model written in it (model/)
design/                       these documents; problems_solved/ holds the problems and their prose
```

The core is one schema id, `phase`, written as eight part-files: one for `Element` and one per concern. Gulliver unions the files of an id, so a
part can be added without touching the others [A2]. Other schema files are named `<id>.schema.yaml` and found by the
`schemas/**/*.schema.*` glob in `gulliver.yaml`. The directories group modules for a reader; Gulliver finds files by
id and ignores the layout [A4].

## Namespaces

A schema's **namespace** is the base of the IRIs its classes and properties get (`https://humphries.tech/phase#System`).
Two facts about Gulliver shape the choice (see "What Gulliver does", below):

- A property written on a model element takes the namespace of the element's **type**, so a subclass in one namespace cannot
  be given a value for a property declared on its parent in another.
- Several schema ids may state the same namespace; their declarations of a class are then one class.

From these:

- **Modules that extend the core share its namespace**, `https://humphries.tech/phase#`, stated explicitly in each
  module though each is a separate id [A5]. (`humphries.tech` is the domain Gulliver's own derived IRIs use; its documentation
  says it is owned, so the IRIs can be made to resolve.) This lets `HealthOutcome` be given the core's required `name`.
- **Models** get `https://humphries.tech/phase/model/<model-id>#`, which is what `namespace_base:
  "https://humphries.tech/phase"` in `gulliver.yaml` produces. A model states no namespace of its own [A6].
- **A class or property name is PHASe-wide within a shared namespace.** `System` is one class however many modules mention
  it. Two ids that declare the same class in one namespace are *merged*: every model that loads both gets the union of
  their requirements, and neither module's own check warns. A class would then change meaning with the modules loaded, so
  **no module redeclares a class that another module declares in the same namespace** [A7]: a profile adds subclasses and
  new properties on them, never restating a core class.
- **A module that does not extend the core may use a separate namespace**, and may then reuse a class name, since the two are
  different classes with different prefixes [A9].

The shared namespace is a consequence of Gulliver's present limits, not a principle. When property keys in a model can be
qualified (Gulliver Roadmap item 17), modules can have namespaces of their own.

## Names and ids

| thing | rule | example |
|---|---|---|
| schema id | `phase`, or `phase-<module>`; lower case, hyphens; a composite names the **sector first** | `phase-health-digital` |
| class | UpperCamelCase, singular; unique across the modules that share a namespace [A9] | `ApplicationActual` |
| property | lowerCamelCase; one meaning and one range PHASe-wide [A9] | `conformsTo` |
| model id | `<scenario>-<profiles>`, lower case, hyphens | `brackenshire-digital` |
| element id | kebab-case; letters, digits, `-`, `_` | `ed-royal-infirmary` |
| test file | `<subject>.<topic>.test.yaml` | `core.outcomes.test.yaml` |

(Gulliver's rule for any id: a letter or `_`, then letters, digits, `_` or `-`.)

- **Schema ids carry no version** before 1.0. Gulliver keeps versions in the id and has no version field; PHASe's version
  is recorded once, in the repository ([06](06-versioning.md)) [A8].
- **Where two aspects want one property name for different things** (`cost`, `version`, `volume`), they get different names
  (`unitCost`, `releaseVersion`). Gulliver does not warn when two classes declare one property with different ranges; both
  constraints then apply [A9].
- **Element ids need not encode** abstraction, time, sector or type: `ed-royal-infirmary`, not
  `actual-health-people-component-ed-royal-infirmary`. Those are data or class, and an id should survive a reclassification [A10].

## Changing a module

Adding a class, or an **optional** property, to a module is compatible. **Adding a required property to a core class,
renaming a class or property, or moving an aspect to another concern is breaking:** every model that uses it must change.
Until PHASe has a release process, breaking changes go in a new schema id [A12].

## What Gulliver does (version 0.12.0)

The design leans on these behaviours, each tried on a small example.

- A class may extend eight parents, and every parent's constraints apply.
- A model element has exactly **one** `type:` in YAML. A Turtle model can give a node several types, and the checker
  applies all their shapes. (Gulliver Roadmap item 18.)
- A property key in `properties:` cannot be qualified (`phase:name`); it takes the type's namespace. (Roadmap item 17.)
- Several ids may state one namespace; their declarations of a class union.
- Two schemas in different namespaces may each declare a class with the same name; a model refers to them by different
  prefixes and each element is checked against its own class.
- Undeclared properties on an element are accepted: Gulliver does not close shapes. Declaring a property buys typing and a
  queryable vocabulary, not permission.
- An abstract class cannot be an element's type, so a mixin is abstract and only a concrete class that extends it is used.
- The store does no class inference: a query for every System writes `a/rdfs:subClassOf* default:System`.
- A profile may import another profile; a model that does not name a profile cannot use its types.
- A test file runs unchanged against different models (`gulliver test`).

## What future Gulliver changes would alter

| Gulliver item | effect on this design |
|---|---|
| Roadmap 17, qualified property keys | the shared namespace [A5] could be reversed: modules could have namespaces of their own |
| Roadmap 18, several types per element | combined classes become optional: an element could be typed `HealthOutcome` and `Actual` directly |
| subclass-inclusive queries (not planned) | every core-level query stops needing `a/rdfs:subClassOf*` [O1] |

## Open questions

None at present. The questions of the first draft are resolved in [the register](07-register.md): subclass-inclusive queries are
ordinary queries [O1], and a module that extends the core shares its namespace while an independent sector module may use
its own [O11].
