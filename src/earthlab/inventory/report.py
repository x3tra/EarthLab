"""Generate the Markdown evidence inventory from validated crop profiles.

Run ``uv run --frozen python -m earthlab.inventory.report`` from the
repository root. Reads the crop profiles and source catalogue, validates them,
and replaces data/crop_catalog/INVENTORY.md.
"""

from collections import Counter

from .validate_profiles import ROOT, inventory

OUTPUT = ROOT / "data/crop_catalog" / "INVENTORY.md"


def render(sources, profiles):
    lines = [
        "# EarthLab evidence inventory",
        "",
        "Generated from the crop profiles and source catalogue. See the [research notes](../../SCIENCE.md) for the comparison with the methodology and the interpretation of conflicting observations.",
        "",
        "Counts cover parameter objects, including individual yield observations. Descriptive lists and variety metadata are outside these counts. A variety label describes the stated scope of a claim. Every parameter still needs review before use in a field decision.",
        "",
        "| Profile | Variety | Crop | Region | Estimated | Unknown | Total |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    usage = Counter()
    details = []
    scopes = [
        "variety_specific",
        "crop_reference",
        "regional_reference",
        "estimated",
        "unknown",
    ]
    for entry, data, params in profiles:
        counts = Counter(p["data_type"] for p in params.values())
        title = f"{entry['crop']} · {entry['variety']}"
        numbers = " | ".join(str(counts[s]) for s in scopes)
        lines.append(f"| [{title}](../../{entry['path']}) | {numbers} | {len(params)} |")
        details.extend([f"### {title}", ""])
        for p in params.values():
            usage.update(p["source_ids"])
        metadata = [k for k, v in data["variety"].items() if v is None or v == []]
        if metadata:
            details.append("- Missing variety metadata — " + ", ".join(metadata))
        for name, test in [
            ("Unknown", lambda p: p["value"] is None),
            ("Estimated", lambda p: p["data_type"] == "estimated"),
            (
                "Only the ECOCROP overview cited for a populated reference",
                lambda p: (
                    p["data_type"] == "crop_reference" and p["source_ids"] == ["SRC019"]
                ),
            ),
        ]:
            fields = [
                "`" + path.removeprefix("requirements.") + "`"
                for path, p in params.items()
                if test(p)
            ]
            if fields:
                details.append(f"- {name} — " + ", ".join(fields))
        ids = sorted(data["sources"])
        details.append("- Profile sources — " + ", ".join(ids))
        failed = [
            sid
            for sid in ids
            if sources[sid].get("access_2026_12_19") not in ("200", None)
        ]
        if failed:
            details.append(
                "- Direct download failed on 2026-12-19 — " + ", ".join(failed)
            )
        details.append("")
    lines.extend(
        [
            "",
            "## Evidence gaps by variety",
            "",
            *details,
            "## Source register",
            "",
            "Direct HTTP results are a snapshot from 2026-12-19. A successful response confirms retrieval only. A failure may be temporary. References count parameter citations, including explanations of unknowns. A zero count indicates background or unused material. The [catalogue](sources.json) records publisher, year, intended use and limitations.",
            "",
            "| ID | Source | Type | Access | References |",
            "|---|---|---|---|---:|",
        ]
    )
    for sid, s in sources.items():
        title = s["title"].replace("|", "&#124;")
        lines.append(
            f"| {sid} | [{title}](<{s['url']}>) | {s['source_type'].replace('_', ' ')} | {s.get('access_2026_12_19', 'Pending')} | {usage[sid]} |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(render(*inventory(ROOT)), encoding="utf-8")
