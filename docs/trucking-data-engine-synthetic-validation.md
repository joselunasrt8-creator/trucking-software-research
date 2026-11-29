# Synthetic end-to-end contract validation

**Status:** PARTIAL — preliminary synthetic invariants passed; committed fixture harness execution pending  
**Fixture:** `fixtures/trucking-engine-e2e.synthetic.json`  
**Validator:** `scripts/validate_trucking_engine_synthetic.py`  
**Data classification:** entirely synthetic; no real carrier, broker, load, or accounting records.

## Result

A preliminary in-memory synthetic chain passed 15 assertions covering five-source coverage, explicit versus ambiguous identity links, authorized provenance, T0-effective evidence, unknown required predicates, duplicate gate delivery, null decision reason, append-only late confirmation/contradiction, exact load linkage and lifecycle, economic classification, and unauthorized-source exclusion.

The committed fixture and 19-check validator are the reproducible test artifacts, but the committed validator has **not yet been executed** in the repository environment. Its 19 checks must not be represented as passing until that exact script is run against the committed JSON fixture.

## Interpretation

The preliminary run supports the coherence of a representative synthetic record chain and selected invariants. It does **not** establish full contract correctness, live source adapter behavior, real-world identity accuracy, compatibility with the frozen qualification instrument, or causal/economic value.

## Findings / limits exposed

1. The contract names object types and required semantics but does not yet publish normative machine-readable schemas, key constraints, or event-ordering rules.
2. Deduplication needs a defined idempotency key and conflict policy; the fixture demonstrates a candidate key, not a universally valid one.
3. Economic double-counting is only flagged here by repeated transaction identity. A production calculation still needs cost-category inclusion rules and reconciliation.
4. A booked load after a REVIEW event is possible; the data model must not interpret REVIEW/REJECT as proof of a lost load.
5. The fixture does not establish actual FMCSA source availability or permission for any private dataset.

## Recommendation

Do not propose live implementation yet. First execute the committed fixture validator, then convert the contract into versioned schemas with explicit referential-integrity, temporal, deduplication, access-control, and economic-reconciliation rules. Finally test compatibility against the existing qualification-attempt-v1 instrument without changing its frozen schema. Real acquisition and prospective collection remain separately gated.
