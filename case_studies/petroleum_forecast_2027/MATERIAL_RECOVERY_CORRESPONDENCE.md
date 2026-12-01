# Material recovery correspondence (BAEA-003-B §1 to §5, §7)

Recorded 2026-11-30 by Perplexity Computer. Registers: `registers/PETROLEUM_UTILIZATION_REGISTER.json`, `registers/SPECIALIZED_POLYMER_REGISTER.json`, `registers/RARE_EARTH_TRANSFORMATION_REGISTER.json`.

## The transformation chain is recorded stage by stage

Primary resource, intermediate chemical, finished material, qualified component and functional equipment are kept as separate stages. A quantity at one stage does not stand in for any other stage.

| Chain | Stages with any measurement | Stages with none |
|---|---|---|
| Petroleum to specialized polymer | Primary feedstock demand: IEA's 2027 feedstock share of demand growth (PU-002) | All ten specialized categories at every later stage (SP-001 to SP-010, U-041) |
| Rare earth mineral to component | Export controls in force (official act) and Chinese magnet export tonnage, Jan-Sep 2026 (RE-008, RE-009) | Extraction to metal stages, current interval (RE-001 to RE-007, U-042) |

## The IEA 80% figure

The [IEA Oil Market Report, November 2026](https://www.iea.org/reports/oil-market-report-november-2026?language=en) says LPG/ethane and naphtha "will account for around 80% of the increase next year", and petrochemical feedstocks "will account for almost 80% of 2027 gains".

- Denominator: the 2027 year-on-year increase in world oil demand, about 2 mb/d. That makes roughly 1.6 mb/d, derived from rounded inputs.
- Interval: 2027 annual average compared with 2026.
- Stated condition: "as supply chains normalise". The 2026 base was cut by 2.7 mb/d because of the war, so the 2027 increase is largely a rebound.
- Not established: whether the two labels describe the same quantity, and whether residential LPG falls inside the share (U-038).
- Not transferred: EIA publishes no world product split (PU-001), and OPEC's demand level sits about 3.3 mb/d above the other two (U-039). The IEA distribution is not applied to either.

More feedstock demand, or more feedstock supply, does not establish more engineering thermoplastic, fluoropolymer or elastomer output. The data that do exist describe commodity polymers. ICIS cut its 2026 global supply forecasts by 8% for ethylene and 9% for propylene ([ICIS](https://www.icis.com/explore/resources/news/2026/11/24/11243176/gpca-26-gcc-retains-cost-edge-but-faces-structural-shifts-icis/)). These figures are linked to SP-001 as context only.

## Rare earths

- Stages are separated. [USGS MCS 2026](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf) describes 2025 and was published in February 2026, so it is not a current-interval measurement.
- China's April 2025 licensing of Sm, Gd, Tb, Dy, Lu, Sc and Y remains in force. The suspension of the October 2025 expansion now runs to 2027-01-10 ([Thomson Reuters](https://www.thomsonreuters.com/en-us/help/onesource-global-trade/regulatory-insights/2026/november-9th/china-extends-rare-earth-export-controls-2027)).
- China exported 48,057 t of magnets in Jan-Sep 2026, against 39,826 t a year earlier ([Reuters](https://www.reuters.com/markets/asia/chinas-top-rare-earth-firms-profits-surge-supply-caps-2026-11-16/)). That is a traded quantity. It does not measure production or qualified-component availability.
- Gallium, germanium, antimony and tungsten are not rare earths and are not recorded in this register.

## Links to existing registers

- Dependency edges: G-018 and G-020 (BAEA-003), plus the new candidates G-021 to G-025 (sulfur by-product, sulfuric acid uses, gas-based chemicals, fluorine chain, rare earth stages). None has a quantity.
- Energy channels: these chains fall under E03 (physical transformation) and E02 (resource acquisition) in `registers/ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json`, which already flags E02/E03 double counting as HIGH. No energy quantity is entered for any stage, so nothing can be counted twice yet. The rule carries forward: each stage's energy goes to exactly one channel, and other functional relationships are recorded as references, not as repeated quantities.

## Reconstruction and suppressed consumption (§6, §7)

None of the three forecasts separately represents maintenance, repair or reconstruction demand (PU-001 to PU-003). The treatment is recorded as UNKNOWN (U-040), not as absent. A lower 2026 demand figure does not show that physical requirements were met. It may reflect deferred demand. FSA17 and FSA19 are the designed tests.
