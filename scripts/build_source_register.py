"""Build registers/SOURCE_REGISTER.json from the dated landing-page manifest.

Reproducible: the manifest is the only input. Fields the page did not state stay
"n.a." and are reported as NOT_REPORTED_ON_PAGE, never filled from memory.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "evidence/source_manifests/landing_page_extractions_2026-11-30.json"
OUT = ROOT / "registers/SOURCE_REGISTER.json"

FIELDS = ["source_title", "publisher", "authors", "publication_date", "dataset_version",
          "original_units", "measurement_method", "measurement_period", "geographic_coverage",
          "population_coverage", "system_boundary", "functional_unit", "included_processes",
          "excluded_processes", "funding_provenance", "data_availability", "known_limitations",
          "uncertainty", "licensing"]

# Relevance notes found while reading the manifest (Perplexity Computer, 2026-11-30).
NOTES = {
    "S01-e": "Page fetched was an API query (DE/FR/IT/UK, 1995, GWh). It confirms the access point, not the full dataset.",
    "S05-c": "The page found is FRA safety data. It is not a rail energy source; a rail energy source is still needed (see U-012).",
    "S06-d": "The document retrieved is EPRI report 1016460. The 2013 EPRI report the search targeted was not retrieved (see U-013).",
    "S07-e": "Financed emissions (tCO2e attributed to lending and investment) are not a measure of the financial sector's own operational energy, as the work order states.",
    "S02-a": "Licensing seen on landing page only (dual commercial/non-commercial); not verified (BAEA-002 §12). Supply-chain values are allocated along monetary transactions between sectors (D04). See T-005.",
    "S01-f": "The 2024 chart PDF was read separately: services/rejected split rests on assumed end-use efficiencies (T-004).",
}

# BAEA-002 §4 evidence categories. A = original physical quantities, B = monetary
# records, C = model-derived allocations. A source may hold several. Assigned from
# what the landing page states (units, production type, description); PROVISIONAL
# until a dataset-level audit. NOT_CLASSIFIED where the page does not support a call.
CATEGORIES = {
    "S01-a": (["A"], "Energy balances in ktoe and TJ (page)"),
    "S01-b": (["A"], "National energy statistics: production, consumption, stocks, trade (page)"),
    "S01-c": (["A", "B", "C"], "Physical units and Btu; prices and expenditures in dollars; page states 'estimates' (mixed)"),
    "S01-e": (["A"], "Energy balance quantities in GWh (API response)"),
    "S01-f": (["A", "C"], "Consumption totals from EIA SEDS; services/rejected split from assumed efficiencies (T-004)"),
    "S02-a": (["B", "C"], "Economic core in M EUR at basic prices; physical extensions allocated via monetary input-output (T-005)"),
    "S02-b": (["B", "C"], "Multi-region input-output model (page: model-derived)"),
    "S02-c": (["B"], "Inter-country input-output tables of production, consumption, investment and trade (page)"),
    "S02-d": (["B", "C"], "World input-output tables (page: mixed)"),
    "S02-e": (["B", "C"], "Environmentally extended input-output model (page: model-derived)"),
    "S03-b": (["A"], "Material flows in thousand tonnes (page)"),
    "S04-a": (["A", "B"], "Energy in Btu and expenditures in dollars (page)"),
    "S06-a": (["A"], "Water withdrawals and consumptive use in gallons per day (page); mixed estimation methods"),
    "S07-b": (["A"], "Single-institution operational footprint; carbon chart in tCO2e (emissions, not energy)"),
    "S07-c": (["C"], "Data-centre energy use report (page: model-derived)"),
    "S07-d": (["C"], "Data-centre electricity demand in TWh (page: model-derived)"),
    "S07-e": (["C"], "Financed-emissions attribution standard; attributes client emissions (X-005)"),
    "S08-a": (["B"], "Tax expenditure analysis (monetary)"),
    "S08-b": (["B"], "Utility rate schedules (monetary)"),
    "S08-c": (["B"], "Fossil-fuel support measures in USD (page)"),
    "S08-d": (["B", "C"], "Subsidies in USD and percent of GDP, including estimated external costs (page)"),
    "S08-e": (["B"], "Subsidy dollar amounts (page)"),
    "S08-f": (["B"], "Federal spending and award records (page)"),
    "S09-b": (["A"], "Doubly labelled water measurements (page: direct measurement)"),
    "S10-b": (["A", "C"], "Eddy-covariance flux data with processed/gap-filled products (page: mixed)"),
    "S10-d": (["A"], "Atmospheric CO2 measurements in ppm (page); a concentration, not an energy flow"),
    "S10-e": (["C"], "Net primary production from a satellite-driven model (page: model-derived)"),
}

def main():
    recs = json.loads(MANIFEST.read_text())
    out = []
    for r in recs:
        f = r["fields"]
        row = {"source_id": r["id"], "source_family": r["fam"], "candidate_name": r["name"],
               "source_url": r["source_url"], "retrieval_date": r["retrieved"]}
        for k in FIELDS:
            row[k] = f.get(k, "n.a.")
        row["production_type_stated_on_page"] = f.get("direct_or_model", "n.a.")
        row["evidence_quotes"] = f.get("evidence_quotes", [])
        row["not_reported_on_page"] = [k for k in FIELDS if row[k].strip().lower() == "n.a."]
        row["retrieval_scope"] = "LANDING_PAGE_ONLY"
        row["extraction_method"] = "LLM extraction from one fetched page, instructed to use only page text; not human-verified field by field"
        row["source_checksum"] = "n.a. (landing page, not a versioned file)"
        row["independent_verification_status"] = "NOT_ASSESSED"
        row["dataset_level_audit"] = "NOT_PERFORMED"
        cats, basis = CATEGORIES.get(r["id"], (["NOT_CLASSIFIED"], "Landing page does not support a classification"))
        row["evidence_categories"] = cats
        row["evidence_category_basis"] = basis
        row["evidence_category_status"] = "PROVISIONAL" if cats != ["NOT_CLASSIFIED"] else "NOT_CLASSIFIED"
        if r["id"] in NOTES:
            row["register_note"] = NOTES[r["id"]]
        out.append(row)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(out)} sources -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
