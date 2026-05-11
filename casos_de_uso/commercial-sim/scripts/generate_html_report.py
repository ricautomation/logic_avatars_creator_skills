#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_html_report.py — Genera reporte HTML consolidado del pipeline completo.
"""
import json, sys
from pathlib import Path
from datetime import datetime


def generate(project_dir, output_path):
    project_dir = Path(project_dir)
    results_dir = project_dir / "results"

    sections = []

    # ── Discovery ──
    discovery_files = sorted(results_dir.glob("discovery_results_*.json"))
    if discovery_files:
        with open(discovery_files[-1], encoding="utf-8") as f:
            data = json.load(f)
        results = data.get("results", [])
        avg_eng = data.get("metadata", {}).get("avg_engagement", 0)
        accepts = sum(1 for r in results if r.get("engagement", {}).get("response") == "accepts_call")
        sections.append(("FASE 3: Discovery", f"Engagement: {avg_eng:.2f} | Accepts: {accepts}/{len(results)}"))

    # ── Pitch ──
    pitch_files = sorted(results_dir.glob("pitch_results_*.json"))
    if pitch_files:
        with open(pitch_files[-1], encoding="utf-8") as f:
            data = json.load(f)
        ps = data.get("pitch_stats", {})
        sections.append(("FASE 4: Pitch", f"Ganador: {ps.get('best_pitch','?')} | Conversiones: {ps.get('total_accepts',0)} | WTP: €{ps.get('avg_wtp',0)}"))

    # ── Marketing ──
    mkt_files = sorted(results_dir.glob("marketing_results_*.json"))
    if mkt_files:
        with open(mkt_files[-1], encoding="utf-8") as f:
            data = json.load(f)
        ad = data.get("ad_results", {})
        landing = data.get("landing_results", {})
        best_ad = max(ad, key=lambda x: ad[x].get("avg_ctr", 0)) if ad else "N/A"
        best_landing = max(landing, key=lambda x: landing[x].get("avg_conversion", 0)) if landing else "N/A"
        sections.append(("FASE 5: Marketing", f"Best Ad: {best_ad} | Best Landing: {best_landing}"))

    # ── Build HTML ──
    html = """<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Commercial Simulation — Reporte Completo</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f7fafc;color:#2d3748}
.container{max-width:1000px;margin:0 auto;padding:2rem}
.header{background:linear-gradient(135deg,#1a365d,#2c5282);color:white;padding:2.5rem 2rem;border-radius:0 0 1rem 1rem;margin-bottom:2rem;text-align:center}
.header h1{font-size:2rem;margin-bottom:.5rem}
.card{background:white;border-radius:.75rem;padding:1.5rem;margin-bottom:1.5rem;box-shadow:0 1px 3px rgba(0,0,0,0.1);border:1px solid #e2e8f0}
.card h2{color:#1a365d;font-size:1.25rem;margin-bottom:1rem;padding-bottom:.5rem;border-bottom:2px solid #ed8936}
.fase{background:#f7fafc;border-radius:.5rem;padding:1rem;margin-bottom:.75rem;border-left:4px solid #2c5282}
.fase h3{color:#2c5282;margin-bottom:.25rem}
.fase p{color:#718096;font-size:.9rem}
.report-links{margin-top:1rem}
.report-links a{display:inline-block;background:#ed8936;color:white;padding:.5rem 1rem;border-radius:.5rem;text-decoration:none;margin:.25rem;font-size:.9rem}
.report-links a:hover{background:#dd6b20}
</style></head><body>
<div class="container">
<div class="header"><h1>Commercial Simulation</h1><p>Reporte Consolidado | """ + datetime.now().strftime('%Y-%m-%d %H:%M') + """</p></div>"""

    if sections:
        html += """<div class="card"><h2>Resumen del Pipeline</h2>"""
        for name, summary in sections:
            html += f"""<div class="fase"><h3>{name}</h3><p>{summary}</p></div>"""
        html += "</div>"

    # Links to individual reports
    report_files = sorted(results_dir.glob("*_report_*.html"))
    if report_files:
        html += """<div class="card"><h2>Reports Individuales</h2><div class="report-links">"""
        for rf in report_files:
            html += f"""<a href="{rf.relative_to(results_dir.parent)}">{rf.stem[:20]}...</a>"""
        html += "</div></div>"

    html += """<div style="text-align:center;padding:2rem;color:#718096;font-size:.85rem"><p>PSI260 Commercial Simulation Engine</p></div></div></body></html>"""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Reporte consolidado: {output_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate consolidated HTML report")
    parser.add_argument("--project", required=True, help="Project directory")
    parser.add_argument("--output", required=True, help="Output HTML path")
    args = parser.parse_args()
    generate(args.project, args.output)
