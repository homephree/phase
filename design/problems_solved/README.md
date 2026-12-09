# Problems solved

One problem for each concern, solved for the core alone: the problem model here and its prose beside it. They are the record of what the core was built to answer.
The prose is generated from the problem model (`python tools/gen_problems.py`), so edit `<concern>.problem.model.yaml`. Each was compiled into a world and tests
(see [COMPILING.md](COMPILING.md)); those lived in `examples/scenarios/` until 0.8.0.

| concern | scenario |
|---|---|
| Interest | [Who is affected by missed outpatient appointments](interest.md) |
| Policy | [Cut missed appointments](policy.md) |
| Planning and Investment | [Open a community diagnostic centre](planning-investment.md) |
| Delivery | [Roll out new rota software to three wards](delivery.md) |
| Operations | [Run the ward bed-management service](operations.md) |
| Control | [Clinical-safety sign-off for a new system](control.md) |
| Evidence and Research | [Do text reminders reduce missed appointments?](evidence-research.md) |
