# Manufacturing restoration accounting (BAEA-003-D §6 to §8)

Recorded 2026-11-30 by Perplexity Computer. Registers: `SPATIOTEMPORAL_CAPABILITY_REGISTER.json` (ST-001 to ST-016) and `METALLURGICAL_TRANSFORMATION_REGISTER.json` (MT-001 to MT-012).

## Five correspondences (§7)

Each ST record holds five separate fields: resource, transformation, geographic, temporal and functional. The values are SATISFIED, PARTIALLY_SATISFIED, NOT_SATISFIED or UNKNOWN. `functional_availability` can be ESTABLISHED only when all five are SATISFIED, and the validator and two tests enforce this. All 16 records are currently UNKNOWN on all five, so none is ESTABLISHED. The proposed fields of D §10 include only three of the five, so resource and transformation correspondence were added.

## Equipment that makes equipment (§6)

| Category | Evidence acquired | Record |
|---|---|---|
| Machine tools | 2025 world production EUR 76.1 billion, down 2.8%. China 36%, Germany 13% (down 8%), Japan 10%, United States and Italy about 8% each. German utilization 75.6% against a long-term 86–88%, with insolvencies and job cuts ([VDW](https://www.vdma.eu/documents/d/group-34568/vdw-marktbericht-2025)) | ST-005 |
| Semiconductor equipment | 2025 billings USD 135 billion, by region of purchase, not of manufacture ([SEMI](https://www.semi.org/en/products-services/market-data/equipment)) | ST-006 |
| Furnaces, smelting, chemical processing, electrical systems, testing and certification equipment | None meeting the standard | ST-011, ST-013, ST-015, ST-016 |

The machine-tool figures are monetary and stay in the monetary domain. Another compiler reports USD 86.0 billion for 54 countries ([Gardner via MA-online](https://www.ma-online.com.tw/en/article/cover-story/321)). The boundaries differ, and neither figure measures machine capability (U-060). The recursive link from equipment makers back to manufacturing is candidate edge G-030. FSA30 is to use synthetic fixtures only.

## Metals: production is not capacity, and capacity is not qualified output (§4)

- Steel: 142.4 Mt in October 2026, down 1.1%. Middle East output was down 27.7% in October ([worldsteel](https://worldsteel.org/media/press-releases/2026/october-2026-crude-steel-production/)).
- Aluminium: world primary output was 6.251 Mt in October 2026, down about 1.0% (IAI via [SMM](https://news.metal.com/newscontent/MR372HAUOTGF7W4KJ7GV7WYWCLFMJX7JB2WWRZQ-global-primary-aluminum-output-down-10-yoy-in-october-2026-up-37-mom)).
- Copper: refined production 28,578 kt in 2025 against refinery capacity of 35,646 kt (80.4% utilization). ICSG forecasts +0.4% in 2026 and +3.4% in 2027, with primary electrolytic output constrained by concentrate supply ([ICSG](https://icsg.org/download/2026-10-14-press-release-icsg-copper-market-forecast-2026-2027/?wpdmdl=9365&ind=6acf5c9ee4a67&refresh=f7325336&filename=2026-10-14-ICSG-Forecast-Press-Release.pdf); [ICSG bulletin](https://icsg.org/download/2026-09-24-monthly-press-release/?wpdmdl=9360&refresh=6ab682ebbf0d61790345963)). The forecasts are entered as forecasts.

Specification-compliant output is UNKNOWN for every stage (U-057). Specialty alloys, casting and forging, heat treatment and precision machining have no acquired data.

## Restoration types (§8)

`restoration_type_vocabulary` holds seven types:
- resume existing production
- repair existing equipment
- recommission an idled facility
- reverse a conversion
- replace discontinued equipment
- construct new capacity
- re-establish workforce capability

No single recovery coefficient is used. The only cases acquired are recommissioning (II-017, II-018, and the European restarts in `HISTORICAL_CAPACITY_REVALIDATION.md`). None gives energy, material or time inputs (U-059).

## Energy channels

Requirement types are named, and no quantities are entered, so there is no double counting against E02 or E03. One model estimate is recorded as T03 (model-derived): about 73 TWh in 2025 for logic and memory fabs in six regions excluding China ([Schneider Electric on SEMI data](https://download.se.com/files?p_Doc_Ref=TLA_SERI_Powering_Silicon&p_enDocType=Thought+Leadership+article&p_File_Name=Powering_Silicon_SEMI_2026-11-09_v3.pdf)). It is not a measurement.

## Forecast representation (§9)

None of the D §9 items was found in the EIA documents already retrieved. IEA and OPEC were not checked at this level. The treatment is UNKNOWN (U-058) and is not assumed absent.

## Not established

That geographically distributed capability can, or cannot, support the 2027 recovery. No regional production share is assigned beyond those measured above.
