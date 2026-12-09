# Run the ward bed-management service

*The **Operations** problem. Generated from [`operations.problem.model.yaml`](operations.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` runs a bed-management service and wants to see who it is for, what provides it and who runs it.

The world as it stands:

- One `service`, `Bed management`. It `serves` the `population` `Inpatients`, `addresses` the `need` `A bed when admitted`, and is `realised by` the `system` `Bed board`.
- `Bed board` `replaces` the `system` `Whiteboard and spreadsheet` and is `operated by` the `staff` `Site operations team`. It `complies with` the `standard` `Clinical safety standard`.
- One `process`, `Daily bed meeting`, `implements` `Bed management` and is `performed by` `Site operations team`.
- A second `service`, `Discharge lounge`, has nothing recorded.

## What a model must be able to say

**A service and who it is for** (`n-service`). A `service` `serves` a `population` and `addresses` a `need`.

> Example: `Bed management` `serves` `Inpatients`.

**A system provides a service** (`n-realised`). A `service` is `realised by` a `system`. A `service` with none has nothing recorded behind it.

> Example: `Bed management` is `realised by` `Bed board`.

**A system replaces another** (`n-replaces`). A `system` `replaces` the one it takes the place of.

> Example: `Bed board` `replaces` `Whiteboard and spreadsheet`.

**Who does the work** (`n-staff`). `Staff` `operate` a `system` and `perform` a `process`, and a `process` `implements` a `service`.

> Example: `Daily bed meeting` is `performed by` `Site operations team`.

## Questions

1. **What provides bed management?** (`q-operations-1`) Which `system` `realises` `Bed management`?
   - Expected: `Bed board`, and no other.
   - Leans on: `n-realised`

2. **What did the bed board replace?** (`q-operations-2`) What does `Bed board` `replace`?
   - Expected: `Whiteboard and spreadsheet`.
   - Leans on: `n-replaces`

3. **Which services have no system behind them?** (`q-operations-3`) Which `services` are `realised by` no `system`?
   - Expected: `Discharge lounge`, and no other.
   - Leans on: `n-realised`

4. **What does the site operations team do?** (`q-operations-4`) What does `Site operations team` `operate` or `perform`?
   - Expected: `Bed board` and `Daily bed meeting`.
   - Leans on: `n-staff`

5. **Who is bed management for?** (`q-operations-5`) Which `populations` does `Bed management` `serve`?
   - Expected: `Inpatients`.
   - Leans on: `n-service`
