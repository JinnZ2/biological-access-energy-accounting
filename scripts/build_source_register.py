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
    "S02-a": "Supply-chain values are allocated along monetary transactions between sectors (D04). See T-005.",
    "S01-f": "The 2024 chart PDF was read separately: services/rejected split rests on assumed end-use efficiencies (T-004).",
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
        if r["id"] in NOTES:
            row["register_note"] = NOTES[r["id"]]
        out.append(row)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(out)} sources -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
