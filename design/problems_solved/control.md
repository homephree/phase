# Clinical-safety sign-off for a new system

*The **Control** problem. Generated from [`control.problem.model.yaml`](control.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` is signing off new rota software as clinically safe and wants to see what was decided, on what, and what could go wrong.

The world as it stands:

- One `decision`, `Approve go-live` (date `2027-06-14`). It `decides on` the `project` `Ward rota rollout`, is `owned by` the `owner` `Clinical safety officer`, and was `informed by` the `measure` `Open high-severity hazards` and the `evidence` `Clinical safety case report`.
- `Open high-severity hazards` has the target `0` and `tracks` `Ward rota rollout`.
- One `standard`, `Clinical safety standard`, `owned by` the `owner` `Trust board`.
- Two `risks`, both of which `threaten` `Ward rota rollout`. `Hazard log goes stale` (likelihood `medium`, impact `high`) is `mitigated by` the `control` `Monthly safety review`. `Night staff cannot use the rota` (likelihood `low`, impact `medium`) has no `control`.

## What a model must be able to say

**A decision, what it is about and what it rested on** (`n-decision`). A `decision` `decides on` any element, is `informed by` `measures` and `evidence`, and is `owned by` an `owner`. Its date is text.

> Example: `Approve go-live` `decides on` `Ward rota rollout`.

**A risk and what reduces it** (`n-risk`). A `risk` `threatens` something, with a likelihood and an impact in words, and is `mitigated by` a `control`. A `risk` with no `control` is unmitigated, which can be asked for.

> Example: `Hazard log goes stale` is `mitigated by` `Monthly safety review`.

**A measure tracks something** (`n-measure`). A `measure` `tracks` what it watches and has a target in words.

> Example: `Open high-severity hazards` `tracks` `Ward rota rollout`.

**Who answers** (`n-owner`). A `decision`, a `standard` and a `risk` are `owned by` an `owner`.

> Example: `Clinical safety standard` is `owned by` `Trust board`.

## Questions

1. **What was the go-live decision based on?** (`q-control-1`) What `informed` `Approve go-live`?
   - Expected: `Open high-severity hazards` and `Clinical safety case report`.
   - Leans on: `n-decision`

2. **Which risks are unmitigated?** (`q-control-2`) Which `risks` are `mitigated by` no `control`?
   - Expected: `Night staff cannot use the rota`, and no other.
   - Leans on: `n-risk`

3. **What threatens the rollout, and how badly?** (`q-control-3`) Which `risks` `threaten` `Ward rota rollout`, with what likelihood and impact?
   - Expected: `Hazard log goes stale`: `medium`, `high`. `Night staff cannot use the rota`: `low`, `medium`.
   - Leans on: `n-risk`

4. **Who owns what?** (`q-control-4`) What is `owned by` whom?
   - Expected: `Approve go-live` by `Clinical safety officer`; `Clinical safety standard` by `Trust board`.
   - Leans on: `n-owner`

5. **What is being measured, against what target?** (`q-control-5`) What does each `measure` `track`, and what is its target?
   - Expected: `Open high-severity hazards` `tracks` `Ward rota rollout`, target `0`.
   - Leans on: `n-measure`
