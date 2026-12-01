# Register correspondence audit (BAEA-003-R1 R12)

2026-11-30, Perplexity Computer. Checks that registers from BAEA-003-A to -E keep the eight distinctions in R12 and do not hold the same physical measurement twice. Each row names the fields that carry the distinction.

| Distinction | How the registers keep it | Result |
|---|---|---|
| Interruption events vs physical capacity states | INDUSTRIAL_INTERRUPTION records the event in `operating_status` (for example II-006 PERMANENT_CLOSURE) and the plant's state separately in `capacity_status` with `capacity_status_basis` (II-006: UNKNOWN; whether equipment is decommissioned is not established). Stage state lives in METALLURGICAL_TRANSFORMATION, which points to the II records through `dependency_references` instead of copying them | VERIFIED |
| Historical vs currently verified capacity | SPATIOTEMPORAL_CAPABILITY has separate `historical_capacity` and `current_verified_capacity`; every `current_verified_capacity` is UNKNOWN or a pointer. Defect found: ST-001 `historical_capacity` holds output shares by gross tonnage and ST-005 holds a monetary value. Corrected by a new `historical_capacity_basis` field (PHYSICAL_OUTPUT, MONETARY_PRODUCTION_VALUE, ...) bound to a contract vocabulary; original text kept | CORRECTED |
| Construction commitments vs operational capability | `construction_commitments` (ST-001 orders, ST-002 VLCC orders with delivery years 2028-29) is separate from `operating_status` and `functional_availability`; no record uses ordered capacity as available capacity | VERIFIED |
| Monetary production value vs physical manufacturing capability | ST-005 `measurement_validity` states the values are monetary and not machine counts; `current_verified_capacity` is "UNKNOWN in physical units"; U-060 holds the gap; the new `historical_capacity_basis` makes this machine-checkable | CORRECTED (field added) |
| Material availability vs transformation compatibility | METALLURGICAL_TRANSFORMATION keeps `actual_production` apart from `specification_compliant_output` (all UNKNOWN); SPECIALTY_MAINTENANCE keeps `general_availability` apart from `required_grade_availability`; CHEMICAL_INTERMEDIATE has `functional_grade`; ST records keep `resource_correspondence` apart from `transformation_correspondence` | VERIFIED |
| Contractor availability vs verified service completion | SC-001 keeps `availability_status`, `completion_status` (DEFERRED), seven `joint_conditions` each with status, interval and boundaries, `joint_compatibility` (UNKNOWN) and `verification_outcome` (NOT_VERIFIED). The validator rejects FUNCTIONAL_OPERATION_VERIFIED unless all seven are SATISFIED with overlapping intervals, matching boundaries and evidence | CORRECTED (R06) |
| Production continuity vs maintenance integrity | MAINTENANCE_ACCUMULATION keeps `operating_status` apart from `obligations_identified` and `obligations_completed` (all UNKNOWN), so continued output is not read as completed maintenance. U-048 holds the paired-count gap | VERIFIED |
| Demand suppression vs physical recovery | PETROLEUM_UTILIZATION does not treat lower demand as met requirement; MATERIAL_RECOVERY_CORRESPONDENCE.md states a lower 2026 figure may reflect deferred demand; U-040 records the forecasts' treatment as UNKNOWN; FSA17 and FSA19 (NOT_EXECUTED) are the designed tests | VERIFIED |

## Duplicated measurements

- Seven web-source declarations were byte-identical copies in two or three registers. They are now declared once, in METALLURGICAL_TRANSFORMATION, with `web_source_pointers` in the other registers (R04).
- "Europe has lost around half of its primary smelting capacity since 2022" appears in MT-005 `installed_capacity` and in II-019 `affected_capacity`. It is one secondary-reported statement, not a tonnage, so it cannot be summed twice. MT-005 records installed capacity as UNKNOWN beside it. Left as written.
- II-018 states "175,000 t/yr idle in total (75,000 + 100,000), derived" and references II-007. It is marked derived. Whether II-007 and II-018 overlap in the plants counted is not established from the sources. UNRESOLVED.
- Specialty maintenance records that describe the same material as a specialized polymer record (for example SM-006 and SP-005) point to it with `same_material_as` instead of repeating its data.

## Note 2026-11-30 (BAEA-003-R2 R12): correction of the II-007 / II-018 framing

Perplexity Computer. The R1 text above is kept as written. Its last list item, and the R1 report, framed the open question as "whether II-007 and II-018 overlap in the plants counted". That was a misreading of the records:

- II-007 records ammonia production in Slovakia: chemical manufacturing, 1,600 t/d nameplate, source `EC-QR-2026-06`.
- II-018 records primary aluminium smelting in Slovakia: 175,000 t/yr idle, derived as 75,000 + 100,000, sources `REUTERS-2026-07-09` and `ALULINK-2026-11`.
- The two records have different products, different units, different sources and different physical plants. II-018 lists II-007 in `dependency_references`, which records a related energy-cost driver in the same country. It is not a capacity overlap.
- Status: NO CAPACITY OVERLAP between II-007 and II-018. The question was posed wrongly, and the R1 statement is not resolved by this note; it is withdrawn as a misreading.

Other candidate correspondences, each named by the distinction it involves (R12):

| Pair | Shared evidence | Shared event | Overlapping boundary | Independently represented relationship | Status |
|---|---|---|---|---|---|
| II-017 / II-018 | REUTERS-2026-07-09 | No. II-017 is a Missouri closure and restart; II-018 is Slovak smelters | No. United States vs Central Europe | Yes. Each holds its own plant | Distinct. The two 75,000 t/yr figures are separate potlines in separate countries and must not be read as one |
| II-019 / MT-005 | Same secondary statement ("around half of primary smelting capacity since 2022") | Same | Europe | II-019 records the interruption; MT-005 records installed capacity | Already recorded above: one statement, not summable twice |
| II-019 / II-017, II-018 | REUTERS-2026-07-09, ALULINK-2026-11 | Partly | II-018 lies inside II-019's Europe; II-017 does not | II-019 is unquantified | Whether II-018's tonnage is part of II-019's "half" is UNRESOLVED; II-019 holds no tonnage, so nothing is counted twice |
| II-014 / ST-003 | EnterpriseAM, same passages (`EAM-2026-11-25` ↔ `ENTERPRISEAM-2026-11-25`) | Same reporting | Gulf repair docks | II-014 records the absence of a documented interruption; ST-003 records operating capability and depends on II-014 | Correspondence recorded through the `corresponds_to` link and ST-003 `dependency_references`. Kept as two records because they record different relationships |

No record was consolidated.
