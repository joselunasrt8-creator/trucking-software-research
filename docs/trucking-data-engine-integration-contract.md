# Trucking Data Engine — Integration Contract (Issue #47)

**Status:** specification draft  
**Scope:** source integration and evidence-chain contract only  
**Operational status:** no live carrier qualification, dispatch, booking, payment, or compliance determination is authorized.

## 1. Purpose

Define the minimum interoperable data model connecting five source classes—FMCSA data, carrier records, broker qualification events, load information, and economic outcomes—to a time-aligned, provenance-preserving evidence chain.

The engine produces research evidence and analysis. Its output is not authority to act.

## 2. Canonical flow

```text
FMCSA Data ─────────────┐
Carrier Records ────────┤
Broker Qualification ──┼──> Trucking Data Engine
Load Information ──────┤              |
Economic Outcomes ─────┘              v
                                  Carrier State
                                       |
                                       v
                              Qualification Evidence
                                       |
                                       v
                                  Gate Decision
                                       |
                                       v
                                  Actual Outcome
                                       |
                                       v
                                Economic Analysis
```

The five source classes are independently versioned and permission-checked. Their records are linked; they are not flattened into a single undifferentiated carrier profile.

## 3. Canonical object model

| Object | Meaning | Required identity |
|---|---|---|
| `SourceArtifact` | Immutable or version-bound source payload, document, API response, or event evidence | `source_artifact_id` |
| `CarrierIdentity` | A carrier identity under a named identifier namespace | `carrier_identity_id` |
| `CarrierIdentityLink` | Evidence-supported mapping between two carrier identifiers | `identity_link_id` |
| `CarrierStateSnapshot` | Best-supported state at an explicit as-of time | `carrier_snapshot_id` |
| `QualificationContext` | Broker/customer workflow and applicable qualification scope | `qualification_context_id` |
| `QualificationAttempt` | One carrier against one context at one decision time (T0) | `attempt_id` |
| `QualificationPredicateEvidence` | Evidence supporting, contradicting, or failing to establish one required predicate | `predicate_evidence_id` |
| `GateDecisionEvent` | Observed decision by a named actor/system | `gate_event_id` |
| `ResolutionEvent` | Append-only post-T0 evidence, correction, or resolution | `resolution_event_id` |
| `LoadOffer` | Exact offered load and its commercial/operational terms | `load_offer_id` |
| `LoadLifecycleEvent` | Booking, cancellation, pickup, delivery, or other observed status event | `load_event_id` |
| `EconomicRecord` | Source-backed actual or estimated revenue/cost record | `economic_record_id` |
| `EconomicCalculation` | Reproducible calculation with inputs, formula, scope, and limitations | `economic_calculation_id` |

Identifiers are namespaced. A DOT number, MC/docket number, legal name, broker platform ID, load ID, VIN, and internal carrier ID are not interchangeable. A cross-namespace link requires explicit evidence and a recorded match method. Ambiguous or conflicting matches remain unresolved and cannot be silently joined.

## 4. Common provenance envelope

Every source-derived record MUST preserve, where applicable:

- stable record and source-artifact identity;
- source owner and source class;
- source locator or authorized retrieval reference;
- source dataset/document/schema version;
- source publication or update marker;
- retrieval/observation timestamp;
- event timestamp and effective/valid interval, if supplied;
- ingestion timestamp;
- content digest (SHA-256 for retained byte artifacts);
- field semantics/schema binding;
- access permission, licensing basis, privacy class, and retention rule;
- coverage, known limitations, and derivation lineage.

A hash establishes byte identity, not truth, authority, completeness, or semantic correctness.

## 5. Temporal contract

Do not collapse the following clocks:

| Clock | Meaning |
|---|---|
| `event_time` | When the represented event occurred |
| `valid_from` / `valid_to` | When the fact is asserted to apply in the world |
| `source_updated_at` | When the source says its record/dataset was updated |
| `retrieved_at` | When the collector obtained the source |
| `ingested_at` | When the engine processed the record |
| `decision_time_t0` | When the qualification decision was made |

A carrier snapshot at T0 may use only evidence whose temporal semantics support use at T0. A current snapshot is not a substitute for a historical state. If an evidence source provides only current state and no defensible historical effective time, mark historical applicability `UNKNOWN`.

Late-arriving evidence is appended as a later observation. It may confirm, contradict, or resolve a T0 uncertainty; it must never be rewritten as if it was available at T0.

## 6. Carrier state

A `CarrierStateSnapshot` is a time-bounded projection over separately sourced facts. It MUST retain fact-level source references and states, including:

- carrier identity and identifier-link confidence/status;
- FMCSA registration/census facts;
- operating-authority evidence;
- insurance evidence;
- safety/inspection/violation evidence where applicable;
- out-of-service evidence where applicable;
- carrier-provided equipment/operating facts where authorized;
- effective time, source update time, and retrieval time for each fact.

Do not infer operating authority or insurance from Census registration, a carrier name match, a safety indicator, or another unrelated field. Do not treat an SMS measure alone as a legal operating prohibition. The applicable source and rule must support the exact conclusion.

## 7. Qualification evidence and policy

A qualification attempt is one carrier evaluated against one broker/customer qualification context (and, when relevant, one load context) at T0.

Each required predicate record binds:

- exact `attempt_id`, carrier, and qualification context;
- policy/rule owner and identity/version, if observable;
- whether the condition is regulatory, broker policy, platform requirement, or risk signal;
- exact evidence IDs and source authority;
- evidence effective time and freshness rule;
- predicate result: `SATISFIED`, `NOT_SATISFIED`, or `UNKNOWN`;
- contradictions, exceptions, and limitations;
- reviewer/decision authority if applicable.

FMCSA data establishes only the facts its sources actually support. It does not define a broker's full qualification policy. Proprietary or unobserved rules remain unknown; they must not be reverse-engineered from outcomes and presented as fact.

## 8. Gate decision event

Record the observed platform/broker result separately from researcher assessment:

- `ALLOW`
- `DELAY`
- `REVIEW`
- `REJECT`
- `NOT_OBSERVED`

Preserve the actor/system, decision timestamp, stated reason as displayed or communicated, exact context, and available decision evidence. A missing reason remains null/unknown. Never infer it from a later resolution or load outcome.

## 9. Resolution and load outcome

Use append-only events for evidence submitted after T0, correction of a represented value, changes in underlying carrier state, manual review, load availability, booking, cancellation, pickup, delivery, and service outcome.

Represent whether later evidence:
- confirms the T0 fact;
- contradicts the T0 fact;
- reflects a post-T0 change;
- corrects only the platform representation; or
- cannot resolve the original state.

Do not overwrite the original attempt, T0 snapshots, or observed decision. Link the qualification attempt to a load only when an exact load-offer relationship is evidenced. A rejected attempt does not prove that a load was lost because of the gate unless the link and causal chain are supported.

## 10. Economic record and calculation

Every monetary value must identify currency, amount, basis, period, source records, calculation formula, and whether it is:

- `REALIZED` — supported by completed transaction/accounting records;
- `ESTIMATED` — computed from explicit assumptions and inputs;
- `QUOTED` — offered/expected, not realized;
- `HYPOTHETICAL` — counterfactual scenario;
- `NOT_OBSERVED` or `UNKNOWN`.

Keep gross revenue, contribution margin, and profit distinct. Define included/excluded cost categories and avoid double counting fuel, driver compensation, maintenance, permits, escorts, tolls, detention, and accessorials. Report observed association separately from causal attribution. A hypothetical alternative load or estimated margin is not realized loss.

## 11. Missingness and conflict semantics

The engine must preserve explicit states rather than coerce unknowns:

- `UNKNOWN` — cannot establish from available evidence;
- `MISSING` — expected artifact/field was not supplied or observed;
- `STALE` — evidence fails a stated freshness rule;
- `CONFLICTING` — admissible sources disagree;
- `UNAUTHORIZED` — source use is not permitted for this purpose;
- `UNMATCHED` — identity linkage is not established;
- `NOT_APPLICABLE` — documented reason condition does not apply.

None of these states is a pass, zero, or proof of a negative fact. If a predicate required for an experimental gate is not established, the gate's research determination remains non-positive/indeterminate under the separately frozen experiment contract.

## 12. Source-to-entity map

| Input class | Primary objects | Boundary |
|---|---|---|
| FMCSA data | `SourceArtifact`, `CarrierIdentity`, `CarrierStateSnapshot` | Regulatory/agency facts only; each dataset and field needs its own semantic and temporal binding |
| Carrier records | `SourceArtifact`, `CarrierIdentityLink`, `CarrierStateSnapshot` | Use only records supplied with permission; minimize driver and commercially sensitive data |
| Broker qualification events | `QualificationContext`, `QualificationAttempt`, `GateDecisionEvent` | Preserve actual represented state, observed rule, and decision; proprietary logic remains unknown |
| Load information | `LoadOffer`, `LoadLifecycleEvent` | Link exact offers and lifecycle events; protect customer, shipper, and rate confidentiality |
| Economic outcomes | `EconomicRecord`, `EconomicCalculation` | Actual, estimated, quoted, and hypothetical figures remain separate and traceable |

## 13. Validation fixtures required

The synthetic test corpus must include at least:

1. unambiguous and ambiguous carrier identity matches;
2. duplicate source records and duplicate gate-event delivery;
3. current evidence that cannot support a historical T0 assertion;
4. late-arriving evidence that confirms T0 without rewriting it;
5. late evidence that contradicts T0;
6. conflicting authority/insurance sources;
7. a missing or stale required predicate;
8. unknown proprietary broker rule and unobserved decision reason;
9. load offer unavailable before resolution;
10. load booked despite an earlier review/rejection;
11. realized economics with documented costs;
12. estimated and hypothetical amounts that must not be reported as realized;
13. incomplete cost coverage and double-counting traps;
14. unauthorized carrier/broker data access.

The synthetic end-to-end example must show the five source classes flowing through carrier state, qualification evidence, observed gate decision, resolution, load outcome, and economic calculation. Every synthetic record must be visibly labeled synthetic and excluded from empirical prevalence/value claims.

## 14. Existing repository assets and dependencies

Reuse, do not replace:

- `data/fmcsa/README.md`, source metadata, semantic-binding and temporal-alignment contracts;
- canonical `scripts/acquire_fmcsa_census.py` and its auditors/verifiers;
- `instruments/qualification-attempt-v1/schema.json`, `README.md`, `COLLECTION_PROTOCOL.md`, and validator.

The existing qualification instrument is research-only and requires a frozen reference execution before prospective collection. This integration contract does not silently alter its schema/version.

Dependency ownership remains:

- #21 — eligible carrier frame; currently blocked on exact version-bound Census evidence and semantic binding;
- #23 — portable canonical FMCSA evidence package;
- #28 — StateGate × carrier-qualification experiment and its frozen policy/action boundary;
- #38 — fleet profitability/loss-detection customer and product validation;
- #42 — specialized RGN dispatch-intelligence model;
- #43 — FMCSA Census acquisition investigation; canonical acquirer is authoritative and must be reused, not duplicated;
- #44 — separate FMCSA experiment preregistration.

This issue specifies interfaces between workstreams; it does not claim these prerequisites have completed.

## 15. Access, privacy, and execution boundary

- Public data must be used within source terms and applicable restrictions.
- Carrier-, broker-, customer-, shipment-, and driver-level records require appropriate authorization and purpose limitation.
- Minimize direct personal identifiers; store sensitive raw evidence outside Git in access-controlled storage.
- Apply documented retention/deletion requirements to source artifacts and derived records.
- Do not commit secrets or confidential operational data.
- No autonomous qualification, booking, dispatch, payment, safety certification, or compliance determination is introduced here.
- Data-engine outputs are evidence/analysis, not execution authority.

## 16. Minimum access for a prospective real pilot

At minimum, a later separately authorized pilot would require:

1. exact, retrievable, version-bound FMCSA source artifacts and field semantics required by the frozen predicate;
2. permissioned carrier records for the participating carrier(s);
3. permissioned broker/platform qualification-attempt records, including T0 represented state, observed decision, and stated reason where available;
4. exact load-offer identity and subsequent lifecycle status;
5. accounting/operational records adequate to substantiate realized revenue and included costs;
6. a named policy owner, data custodian, human decision authority, and authorized study protocol;
7. a defined privacy, security, access, retention, and deletion plan.

Absence of any required access is recorded as a blocker; no synthetic substitute may be presented as real evidence.

## 17. Terminal determination

The specification work must record exactly one terminal outcome from Issue #47:

- `TRUCKING_DATA_ENGINE_CONTRACT_SPECIFIED`
- `TRUCKING_DATA_ENGINE_SPECIFIED_WITH_LIMITATIONS`
- `NARROW_SCOPE_REQUIRED`
- `BLOCKED_BY_SOURCE_EVIDENCE`
- `BLOCKED_BY_DATA_ACCESS`
- `NO_COHERENT_END_TO_END_JOIN`
- `INSUFFICIENT_EVIDENCE`

A positive specification result authorizes only a separate implementation proposal. It does not establish source availability, eligibility, false-gate incidence, or economic value.
