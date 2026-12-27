"""Analytics aggregation helpers for EcoScan AI dashboard."""

from __future__ import annotations

from typing import Any, Dict, List

from app.waste_knowledge import WASTE_CATEGORIES

DRY_STREAM_CATEGORIES = {"Dry Waste", "Paper Waste", "Plastic Waste", "Metal Waste", "Glass Waste"}


def compute_dashboard_stats(scans: List[Dict[str, Any]], database_backend: str) -> Dict[str, Any]:
    counts: Dict[str, int] = {name: 0 for name in WASTE_CATEGORIES}
    counts["Unknown"] = 0

    total = len(scans)
    confidence_sum = 0.0
    identified_count = 0

    for scan in scans:
        cat = scan.get("waste_category", "Unknown")
        counts[cat] = counts.get(cat, 0) + 1
        confidence_sum += float(scan.get("confidence", 0.0))
        if scan.get("identified", False) and cat != "Unknown":
            identified_count += 1

    dry_total = sum(counts.get(cat, 0) for cat in DRY_STREAM_CATEGORIES)
    wet_total = counts.get("Wet Waste", 0)
    ewaste_total = counts.get("E-Waste", 0)
    hazardous_total = counts.get("Hazardous Waste", 0)
    unknown_total = counts.get("Unknown", 0)

    return {
        "total_scans": total,
        "dry_waste_count": dry_total,
        "wet_waste_count": wet_total,
        "e_waste_count": ewaste_total,
        "hazardous_count": hazardous_total,
        "unknown_count": unknown_total,
        "avg_confidence": round(confidence_sum / total, 1) if total > 0 else 0.0,
        "identified_rate": round((identified_count / total) * 100.0, 1) if total > 0 else 0.0,
        "category_counts": counts,
        "database_backend": database_backend,
    }
