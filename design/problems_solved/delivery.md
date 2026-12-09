# Roll out new rota software to three wards

*The **Delivery** problem. Generated from [`delivery.problem.model.yaml`](delivery.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` is rolling out new rota software and wants to see what the project produces, what it chose and who answers for it.

The world as it stands:

- One `project`, `Ward rota rollout`, `owned by` the `owner` `Chief nurse`. It `incurs` the `cost` `Rota licences`.
- It `produces` two `outputs`: `Configured rota system` and `Briefed staff`. `Configured rota system` `complies with` the `standard` `Clinical safety standard`.
- It `has` two `options`: `Buy a rota product` and `Extend the HR system`.

## What a model must be able to say

**A project produces outputs** (`n-produces`). A `project` is a bounded piece of work that `produces` `outputs`.

> Example: `Ward rota rollout` `produces` `Briefed staff`.

**A project has options** (`n-project-options`). A `project`, like a `programme`, `has` `options`.

> Example: `Ward rota rollout` `has the option` `Buy a rota product`.

**Who answers and what it costs** (`n-accountable`). A `project` is `owned by` an `owner` and `incurs` `costs`.

> Example: `Ward rota rollout` is `owned by` `Chief nurse`.

**An output is held to a standard** (`n-output-standard`). An `output` `complies with` a `standard`. One with none is not held to any, which can be asked for.

> Example: `Configured rota system` `complies with` `Clinical safety standard`.

## Questions

1. **What does the project produce?** (`q-delivery-1`) What `outputs` does `Ward rota rollout` `produce`?
   - Expected: `Configured rota system` and `Briefed staff`.
   - Leans on: `n-produces`

2. **Which outputs are held to no standard?** (`q-delivery-2`) Which `outputs` `comply with` no `standard`?
   - Expected: `Briefed staff`, and no other.
   - Leans on: `n-output-standard`

3. **What were the options?** (`q-delivery-3`) What `options` does `Ward rota rollout` have?
   - Expected: `Buy a rota product` and `Extend the HR system`.
   - Leans on: `n-project-options`

4. **Who answers for the project?** (`q-delivery-4`) Who is `Ward rota rollout` `owned by`?
   - Expected: `Chief nurse`.
   - Leans on: `n-accountable`
