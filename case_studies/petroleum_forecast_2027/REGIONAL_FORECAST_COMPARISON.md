# Regional forecast comparison: Saudi Arabia and Russia (BAEA-003-A §5, §6, FSA14 inputs)

Recorded 2026-11-30 by Perplexity Computer. Aggregate national and regional levels only. Facility names that appear in cited news reports are not repeated here (BAEA-003-A §5).

## What each source publishes

| Quantity | EIA STEO Nov 2026 (inputs to 2026-11-05) | IEA OMR Nov 2026 (published 2026-11-13) | OPEC MOMR Nov 2026 (2026-11-11) |
|---|---|---|---|
| Saudi crude, Sep 2026 | 8.1 (Oct vintage), 8.5 (Nov vintage) | 8.93 | not transcribed |
| Saudi crude, Oct 2026 | 9.3 (first value) | 9.99 | not transcribed |
| Saudi forecast path after Oct 2026 | not published at country level (U-033) | not on summary page | not transcribed |
| Russia crude, Oct 2026 | 8.781 | 8.73 | 8.67 (secondary sources, reported) |
| Russia total liquids 2027 | 10.27 (Oct vintage 10.52) | not on summary page | not transcribed |

Units: million b/d. EIA values: `evidence/derived/steo_regional_series.json`, produced by `scripts/extract_regional_series.py` from the preserved workbooks and pinned by `experiments/known_answer_tests/test_steo_regional_revisions.py`. IEA values: [IEA Oil Market Report, November 2026](https://www.iea.org/reports/oil-market-report-november-2026?language=en). OPEC values are not transcribed until the report is preserved from OPEC directly; only the world totals are used ([IEF comparative analysis](https://www.ief.org/news/comparative-analysis-of-monthly-reports-on-the-oil-market-81)).

2026-12-31 (WO-MOMRPULL1): the MOMR files preserved from OPEC were removed from `evidence/original/opec_momr/` pending OPEC's answer to a permissions request; the world totals used from them (105.72, 108.28, +2.55 mb/d) stay in PU-003 and TP-009 with the OPEC Secretariat named as the copyright holder. The 8.67 above is IEF's secondary reporting, not a value read from the MOMR.

The sources differ for the same month (Saudi October: 9.3 vs 9.99). The difference is unresolved. It is not attributed to error in either source.

## Saudi Arabia: dated changes relative to the EIA cutoff

`registers/CONDITION_CHANGE_REGISTER.json` CC-002 to CC-010.

- Before the cutoff: August Red Sea loadings fell from 3.8 to 2.2 million b/d and Saudi supply fell to 6 million b/d, per IEA as quoted by [AP](https://apnews.com/article/yemen-houthis-iran-strait-mokha-shipping-ab2e69eb2959979bae44eb4d45ae637e). On 2026-09-08 the Energy Ministry confirmed temporary suspensions at southern facilities ([AP](https://apnews.com/article/saudi-arabia-yemen-houthis-4ad9446f0bb8c096750c84b6e1ba86b8)). The cross-country export pipeline was shut on 2026-09-11 and restarted before October, which EIA reflects (STEO-2026-11-PDF p.6).
- After the cutoff: four claimed attacks on the pipeline system in November and claimed attacks on refineries were not confirmed by Saudi authorities ([Reuters factbox](https://www.reuters.com/world/middle-east/houthi-attacks-saudi-arabia-2026-11-19/)). On 2026-11-26 the Ministry confirmed a strike that suspended some refinery operations ([CNN](https://edition.cnn.com/2026/11/26/middleeast/houthi-saudi-oil-refinery-strike-satellite-imagery-intl)). On 2026-11-30 Aramco's CEO said output could rise to 12 million b/d within 10 days ([Dow Jones](https://www.morningstar.com/news/dow-jones/202611302830/saudi-aramco-can-raise-oil-output-to-12-million-barrels-a-day-within-10-days-ceo-says)).

EIA states that the November forecast "does not specifically account for market events after" 2026-11-05 (FA-007). The post-cutoff events are outside its stated scope. This establishes an investigation requirement (U-036). It is not a finding that the forecast omitted something it claimed to cover.

## Russia: measurement regime and processing

- On 2026-09-28 Decree No. 686 restricted publication of refinery throughput, output and export data ([Reuters](https://www.reuters.com/business/energy/putin-further-restricts-disclosures-about-russian-energy-refining-2026-09-28/)). Throughput figures after that date are third-party estimates (CC-020).
- Two industry sources put runs at about 3 million b/d on 2026-11-18, down from over 700,000 t/d at end-October ([Reuters](https://www.reuters.com/business/energy/drone-attacks-nearly-halve-russias-november-oil-refining-sources-say-2026-11-18/)). Rystad put runs at 2.6-2.7 million b/d and reported unprocessed crude diverted to exports ([Rigzone/Bloomberg](https://www.rigzone.com/news/wire/rystad_says_russian_refinery_runs_drop_to_lowest_in_decades-28-nov-2026-185187-article/)).
- In October, IEA crude supply rose to 8.73 from 8.52 while refining was already under attack. One month of data does not establish a relationship. It does show that refinery losses need not reduce crude output proportionally (BAEA-003-A §6).

EIA's own revision trace: June, July and first-published August crude all equal 8.848; August was later revised to 8.723 (U-032). Russia 2027 liquids moved from 10.52 to 10.27 between vintages; the cause is not stated (U-034).

## FSA14 status

NOT_EXECUTED. The next EIA release is 2026-12-08 ([EIA STEO](https://www.eia.gov/outlooks/steo/)). FSA14 needs that vintage to compare a revision against the dated changes above.
