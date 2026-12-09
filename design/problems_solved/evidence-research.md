# Do text reminders reduce missed appointments?

*The **Evidence and Research** problem. Generated from [`evidence-research.problem.model.yaml`](evidence-research.problem.model.yaml) by `tools/gen_problems.py`; edit that, not this. Everything here is made up, and it is written for the core alone.*

`Brackenshire Health Partnership` wants to see what it is claiming about text reminders and how well each claim is supported.

The world as it stands:

- Two `claims`: `Text reminders reduce missed appointments` and `Reminders cost more than they save`.
- Three pieces of `evidence`. `Pilot attendance figures` and `Published review of reminder trials` each `support` the first `claim`. `Single-site audit showing no change` `contradicts` it.
- Nothing supports or contradicts the second `claim`.
- The `benefit` `Fewer missed appointments` is `evidenced by` the first `claim`.

## What a model must be able to say

**A claim** (`n-claim`). A `claim` is a statement asserted to be true. It stands whether or not anything bears on it, so an untested `claim` can be asked for.

> Example: `Reminders cost more than they save` is a `claim` with no `evidence`.

**Evidence for and against** (`n-for-and-against`). `Evidence` `supports` or `contradicts` a `claim`, and the two are kept apart, so a contested `claim` can be seen.

> Example: `Single-site audit showing no change` `contradicts` `Text reminders reduce missed appointments`.

**What rests on a claim** (`n-rests-on`). Any element can be `evidenced by` a `claim`: the claim it rests on.

> Example: `Fewer missed appointments` is `evidenced by` `Text reminders reduce missed appointments`.

## Questions

1. **What supports the reminders claim?** (`q-evidence-research-1`) Which `evidence` `supports` `Text reminders reduce missed appointments`?
   - Expected: `Pilot attendance figures` and `Published review of reminder trials`.
   - Leans on: `n-for-and-against`

2. **Which claims are contested?** (`q-evidence-research-2`) Which `claims` have `evidence` both for and against?
   - Expected: `Text reminders reduce missed appointments`, and no other.
   - Leans on: `n-for-and-against`

3. **Which claims are untested?** (`q-evidence-research-3`) Which `claims` have no `evidence` either way?
   - Expected: `Reminders cost more than they save`, and no other.
   - Leans on: `n-claim`

4. **What rests on the reminders claim?** (`q-evidence-research-4`) What is `evidenced by` `Text reminders reduce missed appointments`?
   - Expected: `Fewer missed appointments`.
   - Leans on: `n-rests-on`
