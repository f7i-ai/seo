#!/usr/bin/env python3
"""
Review generated content and pillar coverage.
- Loads pillar_keywords.csv and all .md files from generated_content/
- Clusters slugs by topic prefix
- Maps pillars to clusters and identifies existing pillar pages vs gaps
- Outputs PILLAR_REVIEW.md with update/create recommendations
"""

import csv
import re
from pathlib import Path
from collections import defaultdict

SEO_DIR = Path(__file__).resolve().parent.parent
GENERATED = SEO_DIR / "generated_content"
PILLAR_CSV = SEO_DIR / "pillar_keywords.csv"
OUTPUT_MD = SEO_DIR / "PILLAR_REVIEW.md"

# Slug -> pillar keyword (from pillar_keywords.csv "Keyword" column)
def slugify(s: str) -> str:
    return re.sub(r"[^\w\s-]", "", s).strip().lower().replace(" ", "-").replace("--", "-")

def main():
    # 1. Load pillar keywords
    pillars: list[dict] = []
    if PILLAR_CSV.exists():
        with open(PILLAR_CSV, encoding="utf-8") as f:
            pillars = list(csv.DictReader(f))
    pillar_keywords = [p.get("Keyword", "").strip() for p in pillars if p.get("Keyword")]

    # 2. Collect all content slugs (.md only, exclude drafts and -LINKED)
    slugs: list[str] = []
    for p in GENERATED.rglob("*.md"):
        if "drafts" in p.parts or "-LINKED" in p.stem:
            continue
        # relative path without extension -> blog slug
        rel = p.relative_to(GENERATED)
        slug = rel.with_suffix("").as_posix().replace("/", "-")
        slugs.append(slug)

    # 3. Cluster by topic prefix (heuristic)
    def cluster_for(slug: str) -> str:
        s = slug.lower()
        if s.startswith("predictive-maintenance-for-") or s.startswith("predictive-maintenance-"):
            return "predictive-maintenance"
        if "condition-monitoring" in s or "condition-monitoring" in s:
            return "condition-monitoring"
        if s.startswith("cmms-") or "cmms-" in s or "cmms_" in s:
            return "cmms"
        if s.startswith("maintenance-software") or s.startswith("maintenance-"):
            return "maintenance-software"
        if any(x in s for x in ["vendor", "competitors", "alternatives", "vs-", "comparison", "companies", "startups", "providers", "platforms"]):
            return "vendors-comparisons"
        if s.startswith("sensor") or "sensor" in s or "sensors" in s:
            return "sensors"
        if "reliability" in s or "asset-performance" in s or "apm-" in s:
            return "reliability-apm"
        if "maintenance-strategies" in s or "maintenance-strategy" in s or "preventive" in s or "reactive" in s:
            return "maintenance-strategies"
        if "signal-analysis" in s or "vibration" in s or "rotating-equipment" in s:
            return "signal-vibration"
        if "industrial-compressor" in s or "compressor" in s:
            return "compressor-equipment"
        if "machine-learning" in s or "industrial-data-architecture" in s or "industrial-ai" in s:
            return "ml-data-architecture"
        if "maintenance-operations" in s or "cmms-implementation" in s:
            return "maintenance-operations-cmms"
        return "other"

    by_cluster: dict[str, list[str]] = defaultdict(list)
    for slug in sorted(slugs):
        by_cluster[cluster_for(slug)].append(slug)

    # 4. Map pillar keyword -> existing slug (flexible: slug contains normalized key phrase)
    def normalize(s: str) -> str:
        return re.sub(r"[^\w\s]", "", s).lower().replace(" ", "-").replace("--", "-")

    existing_pillar_slugs = set()
    pillar_found: dict[str, str | None] = {}
    for kw in pillar_keywords:
        pslug = normalize(kw)
        # Match slug that contains the key parts (e.g. "maintenance strategies" -> maintenance-strategies)
        key_parts = [p for p in pslug.split("-") if len(p) > 2]
        found = None
        for s in slugs:
            n = min(5, max(4, len(key_parts)))
            if all(part in s for part in key_parts[:n]):
                found = s
                existing_pillar_slugs.add(s)
                break
        # Fallback: match last 2 significant words (e.g. "complete guide to maintenance strategies" -> maintenance-strategies)
        if not found and len(key_parts) >= 2:
            tail = "-".join(key_parts[-2:])
            for s in slugs:
                if s == tail or s.startswith(tail + "-") or ("-" + tail in s and len(s) < 80):
                    found = s
                    existing_pillar_slugs.add(s)
                    break
        pillar_found[kw] = found

    # Which pillar .md files have a -LINKED version
    linked_stems = set()
    for p in GENERATED.rglob("*-LINKED.md"):
        stem = p.stem.replace("-LINKED", "")
        linked_stems.add(stem)

    # 5. Build report
    lines = [
        "# Pillar & Topic Cluster Review",
        "",
        "Generated from `generated_content/` and `pillar_keywords.csv`.",
        "",
        "## Pillar keywords (from CSV)",
        "",
    ]
    for p in pillars:
        kw = p.get("Keyword", "")
        if not kw:
            continue
        found = pillar_found.get(kw)
        has_linked = found and found in linked_stems
        if found:
            status = f"✅ `{found}`" + (" (has -LINKED)" if has_linked else " — **run link injection**")
        else:
            status = f"❌ no page (add to pillar_keywords and generate)"
        lines.append(f"- **{kw}** → {status}")
    lines.extend(["", "## Topic clusters (by slug prefix/heuristic)", ""])

    for cluster in sorted(by_cluster.keys(), key=lambda c: (-len(by_cluster[c]), c)):
        count = len(by_cluster[cluster])
        lines.append(f"### {cluster} ({count} articles)")
        # Show first 20 slugs
        sample = by_cluster[cluster][:20]
        for s in sample:
            lines.append(f"- `{s}`")
        if count > 20:
            lines.append(f"- ... and {count - 20} more")
        lines.append("")

    # Recommendations
    lines.extend([
        "## Recommendations",
        "",
        "### 1. Update existing pillar content (add internal links)",
        "",
        "Pillars below have a page but no `-LINKED` version. Run link injection so they get Dive Deeper callouts and a Related Guides section:",
        "",
    ])
    need_link_injection = []
    for kw in pillar_keywords:
        found = pillar_found.get(kw)
        if found and found not in linked_stems:
            need_link_injection.append((kw, found))
    if need_link_injection:
        for kw, cand in need_link_injection:
            lines.append(f"- **{kw}**: `python test_link_injection.py generated_content/{cand}.md --pillar`")
    else:
        lines.append("- All pillar pages that exist already have a `-LINKED` version.")
    lines.extend([
        "",
        "### 2. New pillar content for topic clusters",
        "",
        "Clusters with many articles but no pillar page in CSV. Add a new row to `pillar_keywords.csv` and run the SEO generator in pillar mode (or use the pillar prompt) for:",
        "",
    ])
    cluster_hints = [
        ("vendors-comparisons", 51, "e.g. “best predictive maintenance companies” or “maintenance software vendor comparison guide”"),
        ("maintenance-software", 76, "e.g. “maintenance software for manufacturing guide” (CMMS pillar exists; this is broader)"),
        ("cmms", 23, "covered by “maintenance operations and CMMS implementation guide” if that page is treated as pillar"),
        ("reliability-apm", 13, "e.g. “asset performance management (APM) guide for manufacturing”"),
    ]
    for cluster, min_count, hint in cluster_hints:
        count = len(by_cluster.get(cluster, []))
        if count < 5:
            continue
        # Check if any pillar keyword already maps to this cluster
        cluster_slugs = set(by_cluster.get(cluster, []))
        has_pillar = bool(cluster_slugs & existing_pillar_slugs)
        if not has_pillar:
            lines.append(f"- **{cluster}** ({count} articles): {hint}")
    lines.append("")
    lines.append("---")
    lines.append(f"Total content slugs: {len(slugs)}")
    lines.append(f"Pillar keywords: {len(pillar_keywords)}")
    lines.append(f"Existing pillar pages found: {len(existing_pillar_slugs)}")

    OUTPUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT_MD}")
    print(f"Slugs: {len(slugs)}, Pillars: {len(pillar_keywords)}, Existing pillar pages: {len(existing_pillar_slugs)}")

if __name__ == "__main__":
    main()
