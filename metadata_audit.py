#!/usr/bin/env python3
"""
ResistomeLens metadata audit
----------------------------
Audit an NCBI SRA Run Selector metadata CSV without modifying the source file.

Usage:
    python3 metadata_audit.py SraRunTable.csv --outdir results

Outputs:
    metadata_audit_report.md
    metadata_audit.json
    run_level_audit.csv

Requires Python 3.9+ and the standard library only.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any


REQUIRED_COLUMNS = [
    "Run", "BioProject", "BioSample", "Experiment", "Bases", "Bytes",
    "AvgSpotLen", "Collection_Date", "Platform", "Instrument",
    "LibraryLayout", "Assay Type", "LibrarySource", "LibrarySelection",
    "Organism", "Consent",
]
PLACEHOLDERS = {"", "na", "n/a", "not applicable", "unknown", "null", "none"}


def clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def to_int(value: Any) -> int | None:
    try:
        raw = clean(value).replace(",", "")
        return int(raw) if raw else None
    except (TypeError, ValueError):
        return None


def parse_date(value: Any) -> date | None:
    raw = clean(value)
    if not raw:
        return None
    try:
        return date.fromisoformat(raw[:10])
    except ValueError:
        return None


def duplicate_count(values: list[str]) -> int:
    seen = set()
    duplicates = 0
    for value in values:
        if value in seen:
            duplicates += 1
        else:
            seen.add(value)
    return duplicates


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    # utf-8-sig handles a possible UTF-8 BOM from spreadsheet exports.
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("The input file has no CSV header row.")
        fields = [clean(name) for name in reader.fieldnames]
        rows = []
        for row in reader:
            rows.append({clean(k): clean(v) for k, v in row.items() if k is not None})
    return rows, fields


def audit(input_path: Path, outdir: Path) -> dict[str, Any]:
    rows, fields = read_csv(input_path)
    if not rows:
        raise ValueError("The input CSV contains no data rows.")

    missing_columns = [c for c in REQUIRED_COLUMNS if c not in fields]
    if missing_columns:
        raise ValueError(
            "Input is missing required columns: " + ", ".join(missing_columns)
        )

    n = len(rows)
    missing_cells = {}
    placeholder_cells = {}
    for field in fields:
        blanks = sum(clean(r.get(field, "")).lower() == "" for r in rows)
        placeholders = sum(clean(r.get(field, "")).lower() in (PLACEHOLDERS - {""}) for r in rows)
        if blanks:
            missing_cells[field] = blanks
        if placeholders:
            placeholder_cells[field] = placeholders

    runs = [clean(r.get("Run")) for r in rows]
    biosamples = [clean(r.get("BioSample")) for r in rows]
    experiments = [clean(r.get("Experiment")) for r in rows]
    bases_values = [to_int(r.get("Bases")) for r in rows]
    bytes_values = [to_int(r.get("Bytes")) for r in rows]
    avg_lengths = [to_int(r.get("AvgSpotLen")) for r in rows]
    dates = [parse_date(r.get("Collection_Date")) for r in rows]
    valid_bases = [x for x in bases_values if x is not None]
    valid_bytes = [x for x in bytes_values if x is not None]
    valid_lengths = [x for x in avg_lengths if x is not None]
    valid_dates = [x for x in dates if x is not None]

    def counts(field: str) -> dict[str, int]:
        return dict(sorted(Counter(clean(r.get(field, "")) or "[blank]" for r in rows).items()))

    expected_project_ids = sorted(set(clean(r.get("BioProject")) for r in rows))
    strategy_present = "LibraryStrategy" in fields

    # Per-run audit preserves the original fields and adds transparent helper fields.
    outdir.mkdir(parents=True, exist_ok=True)
    run_audit_path = outdir / "run_level_audit.csv"
    seen_runs = set()
    with run_audit_path.open("w", encoding="utf-8", newline="") as handle:
        extra = [
            "collection_date_parsed", "bases_Gbp", "archive_size_GB_decimal",
            "duplicate_run_flag", "placeholder_host_flag", "placeholder_lat_lon_flag",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields + extra)
        writer.writeheader()
        for row in rows:
            run = clean(row.get("Run"))
            duplicate = run in seen_runs
            seen_runs.add(run)
            bases = to_int(row.get("Bases"))
            byte_count = to_int(row.get("Bytes"))
            coll_date = parse_date(row.get("Collection_Date"))
            enriched = dict(row)
            enriched["collection_date_parsed"] = coll_date.isoformat() if coll_date else ""
            enriched["bases_Gbp"] = f"{bases / 1_000_000_000:.6f}" if bases is not None else ""
            enriched["archive_size_GB_decimal"] = f"{byte_count / 1_000_000_000:.6f}" if byte_count is not None else ""
            enriched["duplicate_run_flag"] = str(duplicate).lower()
            enriched["placeholder_host_flag"] = str(clean(row.get("HOST", "")).lower() in PLACEHOLDERS).lower()
            enriched["placeholder_lat_lon_flag"] = str(clean(row.get("lat_lon", "")).lower() in PLACEHOLDERS).lower()
            writer.writerow(enriched)

    report_data = {
        "project": {
            "bioproject_accessions": expected_project_ids,
            "sra_studies": sorted(set(clean(r.get("SRA Study")) for r in rows if clean(r.get("SRA Study")))),
            "run_count": n,
            "unique_run_count": len(set(runs)),
            "unique_biosample_count": len(set(biosamples)),
            "unique_experiment_count": len(set(experiments)),
            "duplicate_run_rows": duplicate_count(runs),
            "duplicate_biosample_rows": duplicate_count(biosamples),
            "duplicate_experiment_rows": duplicate_count(experiments),
        },
        "sequencing": {
            "platform_counts": counts("Platform"),
            "instrument_counts": counts("Instrument"),
            "library_layout_counts": counts("LibraryLayout"),
            "assay_type_counts": counts("Assay Type"),
            "library_source_counts": counts("LibrarySource"),
            "library_selection_counts": counts("LibrarySelection"),
            "organism_counts": counts("Organism"),
            "bases_total": sum(valid_bases),
            "bases_total_Gbp_decimal": sum(valid_bases) / 1_000_000_000,
            "archive_bytes_total": sum(valid_bytes),
            "archive_size_total_GB_decimal": sum(valid_bytes) / 1_000_000_000,
            "archive_size_total_GiB": sum(valid_bytes) / (1024 ** 3),
            "bases_per_run_min": min(valid_bases) if valid_bases else None,
            "bases_per_run_median": statistics.median(valid_bases) if valid_bases else None,
            "bases_per_run_max": max(valid_bases) if valid_bases else None,
            "avg_spot_length_min": min(valid_lengths) if valid_lengths else None,
            "avg_spot_length_median": statistics.median(valid_lengths) if valid_lengths else None,
            "avg_spot_length_max": max(valid_lengths) if valid_lengths else None,
        },
        "collection": {
            "valid_collection_dates": len(valid_dates),
            "distinct_collection_dates": len(set(valid_dates)),
            "collection_date_min": min(valid_dates).isoformat() if valid_dates else None,
            "collection_date_max": max(valid_dates).isoformat() if valid_dates else None,
        },
        "metadata_quality": {
            "input_columns": fields,
            "missing_columns": missing_columns,
            "blank_cell_counts": missing_cells,
            "placeholder_cell_counts": placeholder_cells,
            "library_strategy_column_present": strategy_present,
        },
        "outputs": {
            "run_level_audit_csv": str(run_audit_path.name),
        },
    }

    # Findings are deliberately descriptive; the script does not assign biological confidence.
    findings = []
    if duplicate_count(runs) == 0 and len(set(runs)) == n:
        findings.append("No duplicate Run accessions were found.")
    if duplicate_count(biosamples) == 0 and len(set(biosamples)) == n:
        findings.append("No duplicate BioSample accessions were found.")
    if duplicate_count(experiments) == 0 and len(set(experiments)) == n:
        findings.append("No duplicate Experiment accessions were found.")
    if not strategy_present:
        findings.append(
            "The input CSV does not contain a LibraryStrategy column. "
            "Do not infer LibraryStrategy from Assay Type, LibrarySource or LibrarySelection."
        )
    for field, count in placeholder_cells.items():
        findings.append(
            f"{field} contains {count} placeholder value(s) such as 'not applicable'; "
            "these are not blank cells but indicate unavailable/not-applicable metadata."
        )
    if missing_cells:
        findings.append("One or more fields contain blank cells; inspect the blank_cell_counts.")
    if not missing_cells and not placeholder_cells:
        findings.append("No blank or recognized placeholder cells were found in the exported fields.")

    report_data["findings"] = findings

    # Project-specific comparison to the published analysis of PRJNA1214531.
    if "PRJNA1214531" in expected_project_ids:
        published_bases_gbp = 87.86
        observed_bases_gbp = sum(valid_bases) / 1_000_000_000
        report_data["published_study_comparison"] = {
            "published_study": "Rajput et al. (2025), Science of the Total Environment",
            "doi": "10.1016/j.scitotenv.2025.179691",
            "published_reported_bases_Gbp": published_bases_gbp,
            "current_sra_metadata_bases_Gbp": observed_bases_gbp,
            "difference_Gbp": published_bases_gbp - observed_bases_gbp,
            "difference_percent_of_published_total": (
                (published_bases_gbp - observed_bases_gbp) / published_bases_gbp * 100
            ),
            "interpretation": "Unresolved accounting difference; reconcile before claiming an exact replication."
        }

    json_path = outdir / "metadata_audit.json"
    json_path.write_text(json.dumps(report_data, indent=2), encoding="utf-8")

    # Markdown report
    seq = report_data["sequencing"]
    project = report_data["project"]
    collection = report_data["collection"]
    quality = report_data["metadata_quality"]

    def fmt_counts(d: dict[str, int]) -> str:
        return "; ".join(f"`{k}`: {v}" for k, v in d.items()) or "Not available"

    def fmt_gbp(value: float | None) -> str:
        return "Not available" if value is None else f"{value:,.3f} Gbp"

    lines = [
        "# ResistomeLens — SRA metadata audit",
        "",
        f"**Input file:** `{input_path.name}`  ",
        f"**Records inspected:** {n}  ",
        "**Audit type:** metadata-level validation only; no sequence reads were downloaded or analysed.",
        "",
        "## 1. Dataset identity",
        "",
        f"- BioProject accession(s): {', '.join(project['bioproject_accessions'])}",
        f"- SRA Study accession(s): {', '.join(project['sra_studies'])}",
        f"- Run records: {project['run_count']}",
        f"- Unique Run accessions: {project['unique_run_count']}",
        f"- Unique BioSample accessions: {project['unique_biosample_count']}",
        f"- Unique Experiment accessions: {project['unique_experiment_count']}",
        f"- Duplicate Run rows: {project['duplicate_run_rows']}",
        f"- Duplicate BioSample rows: {project['duplicate_biosample_rows']}",
        f"- Duplicate Experiment rows: {project['duplicate_experiment_rows']}",
        "",
        "## 2. Sequencing metadata profile",
        "",
        f"- Platform: {fmt_counts(seq['platform_counts'])}",
        f"- Instrument: {fmt_counts(seq['instrument_counts'])}",
        f"- Library layout: {fmt_counts(seq['library_layout_counts'])}",
        f"- Assay type: {fmt_counts(seq['assay_type_counts'])}",
        f"- Library source: {fmt_counts(seq['library_source_counts'])}",
        f"- Library selection: {fmt_counts(seq['library_selection_counts'])}",
        f"- Organism label: {fmt_counts(seq['organism_counts'])}",
        f"- Total bases represented in the CSV: {fmt_gbp(seq['bases_total_Gbp_decimal'])}",
        f"- Total archive size represented in the CSV: {seq['archive_size_total_GB_decimal']:,.3f} GB (decimal)",
        f"- Total archive size represented in the CSV: {seq['archive_size_total_GiB']:,.3f} GiB",
        f"- Bases per run (min / median / max): {seq['bases_per_run_min']:,} / {seq['bases_per_run_median']:,.0f} / {seq['bases_per_run_max']:,}",
        f"- AvgSpotLen (min / median / max): {seq['avg_spot_length_min']:,} / {seq['avg_spot_length_median']:,.0f} / {seq['avg_spot_length_max']:,}",
        "",
        "## 3. Collection dates",
        "",
        f"- Valid collection dates: {collection['valid_collection_dates']} of {n}",
        f"- Distinct collection dates: {collection['distinct_collection_dates']}",
        f"- Date range: {collection['collection_date_min']} to {collection['collection_date_max']}",
        "",
        "## 4. Metadata quality and items requiring review",
        "",
    ]
    lines.extend(f"- {item}" for item in findings)
    if not strategy_present:
        lines.extend([
            "",
            "**Important:** `LibraryStrategy` is not present in this exported CSV. The file reports `Assay Type`, `LibrarySource`, and `LibrarySelection`, which are separate metadata fields. The Run Selector's earlier page showed an `Exome` strategy facet; this cannot be reconciled from this CSV alone. Inspect representative SRA Experiment/Run records or the full SRA XML before assigning a strategy label.",
        ])
    lines.extend([
        "",
        "## 5. Interpretation limits",
        "",
        "- This audit checks the exported metadata only. It does not assess read quality, adapter contamination, taxonomic composition, AMR genes or biological validity.",
        "- `Bases` is the sequence-base total reported by SRA for each run; it is not a measure of read quality or usable AMR coverage.",
        "- `AvgSpotLen` is reported as supplied by SRA; do not treat it as a quality score.",
        "- `not applicable` values are recorded as placeholders, not silently converted into measured values.",
        "- No AMR prevalence, resistance phenotype, gene expression, plasmid transfer or host association can be inferred from this metadata table.",
        "",
    ])
    if "published_study_comparison" in report_data:
        comparison = report_data["published_study_comparison"]
        lines.extend([
            "## 6. Comparison with the published study",
            "",
            "A 2025 paper by Rajput et al. reports analysis of 190 monthly Pune wastewater samples using nanopore shotgun sequencing and reports **87.86 Gbp** of sequence data. The current SRA Run Selector CSV sums to **"
            f"{comparison['current_sra_metadata_bases_Gbp']:.3f} Gbp** across its `Bases` field.",
            "",
            f"- Published paper total: {comparison['published_reported_bases_Gbp']:.2f} Gbp",
            f"- Current SRA CSV total: {comparison['current_sra_metadata_bases_Gbp']:.3f} Gbp",
            f"- Difference: {comparison['difference_Gbp']:.3f} Gbp ({comparison['difference_percent_of_published_total']:.2f}% of the published total)",
            "",
            "**This is an unresolved data-accounting discrepancy, not evidence of an error.** Possible causes must be checked against the paper's methods, deposited run list, data-processing stage and SRA record versions. ResistomeLens should not claim an exact replication until the difference is reconciled.",
            "",
            "Reference: Rajput et al. (2025), *Metagenomics based longitudinal monitoring of antibiotic resistome and microbiome in the inlets of wastewater treatment plants in an Indian megacity*. *Science of the Total Environment*, 986, 179691. https://doi.org/10.1016/j.scitotenv.2025.179691",
            "",
        ])
    lines.extend([
        "## 7. Reproducibility",
        "",
        "Run the audit with:",
        "",
        "```bash",
        "python3 metadata_audit.py SraRunTable.csv --outdir results",
        "```",
        "",
        "The script writes `metadata_audit.json`, `metadata_audit_report.md`, and `run_level_audit.csv`.",
        "",
        "## 8. Dataset references",
        "",
        "- NCBI BioProject: https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1214531",
        "- NCBI SRA download and metadata documentation: https://www.ncbi.nlm.nih.gov/sra/docs/sradownload/",
        "- Related published study: Rajput et al. (2025), *Science of the Total Environment*, DOI: https://doi.org/10.1016/j.scitotenv.2025.179691",
        "",
    ])
    report_path = outdir / "metadata_audit_report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")

    return report_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit an NCBI SRA Run Selector metadata CSV.")
    parser.add_argument("input_csv", type=Path, help="Path to SraRunTable.csv or SraRunInfo.csv")
    parser.add_argument("--outdir", type=Path, default=Path("results"), help="Output directory (default: results)")
    args = parser.parse_args()

    if not args.input_csv.is_file():
        raise SystemExit(f"Input file not found: {args.input_csv}")

    result = audit(args.input_csv, args.outdir)
    print(f"Audited {result['project']['run_count']} records.")
    print(f"Report: {args.outdir / 'metadata_audit_report.md'}")
    print(f"JSON:   {args.outdir / 'metadata_audit.json'}")
    print(f"CSV:    {args.outdir / 'run_level_audit.csv'}")


if __name__ == "__main__":
    main()
