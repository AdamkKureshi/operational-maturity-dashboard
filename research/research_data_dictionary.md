# Research export data dictionary v1.0

The export reports computational runs only. The enclosing JSON object contains `payload` and `sha256`, a content checksum calculated over canonical UTF-8 JSON with sorted object keys and compact separators. The payload includes model version 0.1 and schema version 1.0. CSV tables derive from this JSON; blank numeric CSV values mean null, not zero.

## Payload groups

| Field | Representation | Meaning |
|---|---|---|
| schema_version | string | Export contract version |
| model_version | string | Simulation equation and catalogue version |
| provenance.profile_id | controlled string | Synthetic archetype ID or custom hypothetical profile |
| provenance.data_origin | controlled string | synthetic_hypothetical |
| provenance.cost_unit | string | Hypothetical budget units |
| provenance.effect_unit | string | Capability score points |
| provenance.interpretation | string | Limits on causal or forecast interpretation |
| scope.comparison | string | included or not_selected |
| scope.active_sensitivity | string or null | Selected sensitivity dimension, if comparison exists |
| scope.sensitivity | string | included, not_selected or not_available |
| scope.opportunity_reference | controlled label or null | Selected comparison reference if applicable |
| scope.opportunity_differences | list | Alternative label and signed RCI difference; only feasible pairs |
| scope.comparison_ranks | object | Portfolio label to RCI rank; null if infeasible |
| catalogue | list | Complete versioned intervention assumptions |
| runs | list | Ordered computational run records |

## Intervention catalogue

| Field | Type and unit | Meaning |
|---|---|---|
| id | string | Intervention identifier I01–I08 |
| name, description | strings | Controlled package labels and description |
| cost | number, hypothetical units | Assumed positive intervention cost |
| duration_months | integer | Descriptive duration only |
| effects | object, domain to points | Assumed change for each of six domains |
| prerequisites | list of IDs | Non-cyclic feasibility rules |
| assumption_source, version | strings | Synthetic provenance and model version |

## Runs

| Field | Type | Meaning |
|---|---|---|
| run_id | string | S for simulator, C for comparison, T for sensitivity; deterministic within package |
| analysis | string | simulation, comparison, effectiveness, weighting or budget |
| portfolio | controlled string | Reference strategy or current simulator selection |
| parameters | object | Sensitivity multiplier and intervention ID (null = all), weighting scheme, or changed budget; empty for reference runs |
| inputs.baseline_scores | object | Exactly six domain scores, 0–100 |
| inputs.budget | number | Nonnegative hypothetical units |
| inputs.selected_interventions | list | Unique catalogue IDs |
| inputs.weights | object | Six nonnegative weights summing to 1 |
| inputs.effectiveness_multipliers | object | Nonnegative multiplier for each selected intervention |
| outputs.feasible | boolean | Budget and prerequisites satisfied |
| outputs.constraint_violations | list | Human-readable constraint descriptions |
| outputs.total_cost | number | Sum of selected costs |
| outputs.remaining_budget | number | Budget minus cost; negative signals shortfall |
| outputs.budget_utilisation | number or null | 100 times cost divided by budget; null for zero budget |
| outputs.baseline_rci | number | Weighted baseline composite |
| outputs.simulated_scores | object or null | Bounded post-intervention scores by domain |
| outputs.domain_score_changes | object or null | Post minus baseline by domain |
| outputs.simulated_rci | number or null | Weighted post-intervention composite |
| outputs.rci_change | number or null | Simulated minus baseline RCI |
| outputs.minimum_domain_score | number or null | Lowest post-intervention capability |
| outputs.gain_per_budget_unit | number or null | RCI gain divided by expenditure; null for no expenditure |

Simulation-dependent outputs remain null for infeasible portfolios. The CSV run summary flattens inputs and scalar outputs and includes JSON-encoded lists/maps. The domain table carries run_id, domain_id, baseline_score, weight, simulated_score and score_change. The intervention assumptions table expands catalogue effects into domain rows. Opportunity differences are reference, alternative and rci_difference. No organisation/assessor names, participant IDs, response items, interaction times or confidence values are exported.
