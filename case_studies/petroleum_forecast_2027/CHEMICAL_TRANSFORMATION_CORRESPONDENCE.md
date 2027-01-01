# Chemical transformation correspondence (BAEA-003-C §2 to §5, §7)

Recorded 2026-11-30 by Perplexity Computer. Register: `registers/CHEMICAL_INTERMEDIATE_REGISTER.json` (CI-001 to CI-018). The allocation questions in BAEA-003-C §5 are answered in `registers/PETROLEUM_UTILIZATION_REGISTER.json`; the README reconciliation explains why there is only one register.

## Feedstock, process energy and non-petroleum dependencies

| Chemical | Primary dependency recorded | Petroleum relation | Evidence |
|---|---|---|---|
| Elemental sulfur (CI-001) | By-product of sour gas sweetening and refining (G-021) | By-product of processing; not a crude feedstock use | [IFPRI](https://www.ifpri.org/blog/how-are-fertilizer-markets-coping-with-the-continued-closure-of-the-strait-of-hormuz/) |
| Sulfuric acid (CI-002) | Elemental sulfur and smelter acid (G-022) | Indirect, through sulfur | [Reuters](https://www.reuters.com/markets/commodities/iran-wars-sulfurous-fallout-spreads-copper-nickel-2026-04-17/) |
| Ammonia, methanol (CI-011, CI-012) | Natural gas (G-023) | Not crude-derived for the producers reported | [UN News / ITC](https://news.un.org/en/story/2026/08/1168074) |
| Hydrogen (CI-014) | Natural gas, among other routes (G-023) | Varies by route | none acquired |
| Fluorochemicals, fluorides (CI-007, CI-008) | Fluorspar and hydrogen fluoride (G-024) | Process energy only, as far as recorded | none acquired |
| The other ten categories | not recorded | UNKNOWN | none acquired |

A trade quantity is not a production quantity, and a production quantity is not availability at a required grade. On mirror trade data, sulfur exports fell from 13.5 to 9 million t in 1H26, with the Gulf accounting for almost three quarters of the fall ([IFPRI](https://www.ifpri.org/blog/how-are-fertilizer-markets-coping-with-the-continued-closure-of-the-strait-of-hormuz/)). That is a measured change in trade. It says nothing about grade-level availability of sulfuric acid at any particular plant.

## Grade

No record yet separates grades. Every `functional_grade` field is UNKNOWN. Aggregate tonnage is not entered as a substitute for grade (§7; FSA21).

## Downstream effects reported

IFPRI reports that a U.S. phosphate producer idled two plants in late August and that a Saudi producer cut its phosphate guidance, in both cases because of sulfur supply. These are linked to CI-001 and CI-002 as reported effects. They are not measured capacity losses, and BAEA-003-E's interruption register is where they now sit.
