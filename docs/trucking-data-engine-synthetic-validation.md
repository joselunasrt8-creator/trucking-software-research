# Synthetic end-to-end contract validation

**Status:** PASS — synthetic contract checks only  
**Fixture:** `fixtures/trucking-engine-e2e.synthetic.json`  
**Validator:** `scripts/validate_trucking_engine_synthetic.py`  
**Data classification:** entirely synthetic; no real carrier, broker, load, or accounting records.

## Result

The validator passed 19 deterministic checks across the five source classes and the complete evidence chain:

- explicit confirmed identity link and unresolved ambiguous name match;
- authorized source provenance;
- T0 exclusion of future-effective evidence;
- missing, stale, and proprietary predicates remain unknown;
- duplicate gate-event delivery is detected by stable deduplication key;
- observed decision reason remains null rather than inferred;
- late confirmation and contradiction are appended after T0;
- unavailable load remains not observed; exact load offer is separately linked;
- booking and delivery are recorded as lifecycle events;
- realized, estimated, and hypothetical amounts remain distinct;
- economic records retain source references;
- duplicate cost transaction is detectable;
- unauthorized source cannot support a predicate.

## Interpretation

This demonstrates that a coherent synthetic record chain can be represented and that selected invariants can be checked mechanically. It does **not** prove the production contract is complete, that live source adapters work, that identity matching is accurate on real records, that the qualification instrument is compatible without an adapter, or that any gate caused a lost load or economic result.

## Findings / limits exposed

1. The contract names object types and required semantics but does not yet publish normative machine-readable schemas, key constraints, or event-ordering rules.
2. Deduplication needs a defined idempotency key and conflict policy; the fixture demonstrates a candidate key, not a universally valid one.
3. Economic double-counting is only flagged here by repeated transaction identity. A production calculation still needs cost-category inclusion rules and reconciliation.
4. A booked load after a REVIEW event is possible; the data model must not interpret REVIEW/REJECT as proof of a lost load.
5. This fixture does not establish actual FMCSA source availability or permission for any private dataset.

## Recommendation

Do not propose live implementation yet. First convert the contract into versioned schemas and a validator with explicit referential-integrity, temporal, deduplication, access-control, and economic-reconciliation rules. Then test compatibility against the existing qualification-attempt-v1 instrument without changing its frozen schema. Real acquisition and prospective collection remain separately gated.
