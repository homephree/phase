# Who is affected by missed outpatient appointments

*The **Interest** problem. Generated from [`interest.problem.model.yaml`](interest.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` wants to see who is affected by missed outpatient appointments and what each group needs.

The world as it stands:

- Three `populations`: `Long-term condition patients`, `Working-age patients` and `Carers`.
- Three `needs`. `Long-term condition patients` `need` `To be reminded of an appointment` and `Morning appointments`. `Carers` `need` `To know about clinic delays`.
- Nothing is recorded for `Working-age patients`.

## What a model must be able to say

**A population is named** (`n-population`). A `population` is a group of people a plan serves. It stands by itself: a `population` with no `need` recorded is still there, and that absence can be asked for.

> Example: `Working-age patients` is a `population` with no `need`. Asking for every `population` returns it.

**A population needs** (`n-needs`). A `population` `needs` something it requires or wants. The link is owned by the `population`, so one `need` can be shared by several.

> Example: `Carers` `need` `To know about clinic delays`. Asking who needs it returns `Carers`.

## Questions

1. **What do long-term condition patients need?** (`q-interest-1`) What does `Long-term condition patients` `need`?
   - Expected: `To be reminded of an appointment` and `Morning appointments`, and no other.
   - Leans on: `n-needs`

2. **Who needs to know about delays?** (`q-interest-2`) Which `populations` `need` `To know about clinic delays`?
   - Expected: `Carers`, and no other.
   - Leans on: `n-needs`

3. **Whose needs are not recorded?** (`q-interest-3`) Which `populations` have no `need`?
   - Expected: `Working-age patients`, and no other.
   - Leans on: `n-population`, `n-needs`
