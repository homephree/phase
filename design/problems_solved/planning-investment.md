# Open a community diagnostic centre

*The **Planning and Investment** problem. Generated from [`planning-investment.problem.model.yaml`](planning-investment.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` is planning a community diagnostic centre and wants to see the choice it made, what it costs and gains, and what it rests on.

The world as it stands:

- One `programme`, `Community diagnostic centre`. It `has the project` `Fit out the leased unit`, `delivers` the `intervention` `Scans closer to home`, and `depends on` the `programme` `Diagnostic workforce programme`.
- It `has the outcome` `Scans within six weeks`, which `leads to` the `outcome` `Earlier diagnosis` and `yields` the `benefit` `Avoided outsourcing` (amount `£400,000 a year`).
- Two `milestones`: `Business case approved` (date `2027-03`) and `First patient scanned` (date `2028-01`).
- Two `options`. `Lease a unit` has status `preferred`, `incurs` the `cost` `Fit-out of leased unit` (amount `£2 million`), `yields` `Avoided outsourcing` and `uses` the `capability` `Imaging capacity`; it is `favoured by` the `condition` `An empty unit on the high street` and `changes` the `condition` `Scans are done only at the hospital`. `Build new` has status `rejected`, `incurs` `Construction` (amount `£9 million`), `yields` `Avoided outsourcing` and is `limited by` the `condition` `Capital limit`.
- The `programme` is also `limited by` `Capital limit`.
- `Imaging capacity` is `realised by` the `system` `Scanner suite`.

## What a model must be able to say

**A programme and what it holds** (`n-programme`). A `programme` owns its `projects`, `outcomes`, `milestones` and `options`, `delivers` `interventions`, and can `depend on` another `programme`.

> Example: `Community diagnostic centre` `depends on` `Diagnostic workforce programme`.

**Options and the one chosen** (`n-option`). An `option` is a candidate course of action with a status in words. Each `incurs` `costs`, `yields` `benefits` and `uses` `capabilities`, so options can be compared.

> Example: `Lease a unit` is `preferred` and `incurs` `Fit-out of leased unit`.

**Outcomes lead on** (`n-outcome-chain`). An `outcome` `leads to` further `outcomes` and `yields` `benefits`.

> Example: `Scans within six weeks` `leads to` `Earlier diagnosis`.

**Conditions** (`n-constraint`). A `condition` is a fact about the setting. A `programme` or an `option` is `limited by` one; an `option` may also be `favoured by` one, or `change` it. The same `condition` can limit one `option` and favour another.

> Example: `Build new` is `limited by` `Capital limit`; `Lease a unit` is `favoured by` `An empty unit on the high street`.

**Values are text** (`n-text-values`). An amount, a date and a status are text in the core: enough to read, not to add up. Figures belong to a profile.

> Example: `Construction` has the amount `£9 million`.

**A capability and what provides it** (`n-capability`). A `capability` is `realised by` a `system`.

> Example: `Imaging capacity` is `realised by` `Scanner suite`.

## Questions

1. **Which option was chosen?** (`q-planning-investment-1`) Which `option` of `Community diagnostic centre` has the status `preferred`?
   - Expected: `Lease a unit`, and no other.
   - Leans on: `n-option`, `n-text-values`

2. **What does each option cost?** (`q-planning-investment-2`) What `cost` does each `option` `incur`, and how much?
   - Expected: `Lease a unit`: `Fit-out of leased unit`, `£2 million`. `Build new`: `Construction`, `£9 million`.
   - Leans on: `n-option`, `n-text-values`

3. **What is limited by the capital limit?** (`q-planning-investment-3`) What is `limited by` `Capital limit`?
   - Expected: `Community diagnostic centre` and `Build new`.
   - Leans on: `n-constraint`

4. **What does the programme depend on?** (`q-planning-investment-4`) Which `programmes` does `Community diagnostic centre` `depend on`?
   - Expected: `Diagnostic workforce programme`, and no other.
   - Leans on: `n-programme`

5. **What follows from scans within six weeks?** (`q-planning-investment-5`) What does `Scans within six weeks` `lead to` or `yield`?
   - Expected: `Earlier diagnosis` and `Avoided outsourcing`.
   - Leans on: `n-outcome-chain`

6. **When are the milestones?** (`q-planning-investment-6`) What `milestones` does the `programme` have, and when?
   - Expected: `Business case approved` at `2027-03` and `First patient scanned` at `2028-01`.
   - Leans on: `n-programme`, `n-text-values`

7. **What provides the imaging capacity?** (`q-planning-investment-7`) Which `system` `realises` `Imaging capacity`?
   - Expected: `Scanner suite`, and no other.
   - Leans on: `n-capability`

8. **What favours the chosen option, and what does it change?** (`q-planning-investment-8`) Which `conditions` is `Lease a unit` `favoured by`, and which does it `change`?
   - Expected: Favoured by `An empty unit on the high street`. Changes `Scans are done only at the hospital`.
   - Leans on: `n-constraint`
