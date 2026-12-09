# Cut missed appointments

*The **Policy** problem. Generated from [`policy.problem.model.yaml`](policy.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` is setting its policy on missed outpatient appointments, and wants to see what it is trying to achieve, what stands in the way, what it will do about it, and what follows.

The world as it stands:

- One `policy`, `Outpatient access policy`, `sets` two `objectives`: `Missed appointments below 5% by 2028` and `Keep patient contact data lawful`. The first `addresses` the `need` `To be reminded of an appointment`.
- One `problem`: `Patients cannot easily rebook`.
- Three `interventions`. Two are `strategies`: `Text reminders and flexible booking` `achieves` the first `objective` and `incurs` the `cost` `Text message service`; `Consent-based contact` `achieves` the second. The third, `Evening clinics`, is an `intervention` that is not a `strategy` and `achieves` nothing yet.
- `Text reminders and flexible booking` and `Evening clinics` each `remediate` the `problem`.
- Three `outcomes`. `Text reminders and flexible booking` `leads to` `Less need to overbook clinics`; `Consent-based contact` `leads to` `Slower first contact with new patients`; `Evening clinics` `leads to` `Staff rota changes`.

## What a model must be able to say

**A policy sets objectives** (`n-policy-sets`). A `policy` `sets` the `objectives` it is to achieve, and an `objective` can `address` a `need`.

> Example: `Outpatient access policy` `sets` `Keep patient contact data lawful`.

**The kinds of intervention** (`n-intervention-kinds`). A `strategy` is a kind of `intervention`: a structured approach. The model can ask for the `strategies` alone, or for every `intervention`.

> Example: Asking for the `strategies` returns `Consent-based contact` and not `Evening clinics`; asking for every `intervention` returns both.

**An intervention achieves an objective** (`n-achieves`). An `intervention` `achieves` an `objective`. An `objective` with none is unsupported, which is different from one that is achieved.

> Example: `Consent-based contact` `achieves` `Keep patient contact data lawful`.

**An intervention remediates a problem** (`n-problem`). A `problem` stands in the way of an `objective`, and an `intervention` `remediates` it.

> Example: `Evening clinics` `remediates` `Patients cannot easily rebook`.

**An intervention leads to outcomes** (`n-outcome`). An `intervention` `leads to` an `outcome`, whether or not it was intended. What it costs is a `cost` it `incurs`.

> Example: `Consent-based contact` `leads to` `Slower first contact with new patients`.

## Questions

1. **What does the policy set out to achieve?** (`q-policy-1`) Which `objectives` does `Outpatient access policy` `set`?
   - Expected: `Missed appointments below 5% by 2028` and `Keep patient contact data lawful`.
   - Leans on: `n-policy-sets`

2. **What achieves the missed-appointments objective?** (`q-policy-2`) Which `interventions` `achieve` `Missed appointments below 5% by 2028`?
   - Expected: `Text reminders and flexible booking`, and no other.
   - Leans on: `n-achieves`

3. **Which interventions are not strategies?** (`q-policy-3`) Which `interventions` are not `strategies`?
   - Expected: `Evening clinics`, and no other.
   - Leans on: `n-intervention-kinds`

4. **Is any objective unsupported?** (`q-policy-4`) Is there an `objective` that no `intervention` `achieves`?
   - Expected: None.
   - Leans on: `n-achieves`

5. **What deals with the problem?** (`q-policy-5`) Which `interventions` `remediate` `Patients cannot easily rebook`?
   - Expected: `Text reminders and flexible booking` and `Evening clinics`, and no other.
   - Leans on: `n-problem`

6. **What follows from the consent rule?** (`q-policy-6`) What `outcomes` does `Consent-based contact` `lead to`?
   - Expected: `Slower first contact with new patients`, and no other.
   - Leans on: `n-outcome`

7. **Which interventions have a cost recorded?** (`q-policy-7`) Which `interventions` `incur` a `cost`?
   - Expected: `Text reminders and flexible booking`, and no other.
   - Leans on: `n-outcome`
