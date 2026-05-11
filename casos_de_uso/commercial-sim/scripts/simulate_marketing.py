#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
simulate_marketing.py — Simula reacción de avatares a ads y landing pages.
Focus group sintético para optimizar creative assets.

Uso:
    python simulate_marketing.py --personas ./personas --config marketing_config.json --output ./results
    python simulate_marketing.py --personas ./personas --config marketing_config.json --focus ad
"""
import json, sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from generator import clamp

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")


def calculate_ad_ctr(av, ad):
    """Predice CTR para un ad basado en perfil del avatar."""
    vars_map = {
        "open_ai": av.get("VAR_OPEN_AI", 0.5),
        "time_pressure": av.get("VAR_TIME_PRESSURE", 0.5),
        "digital_gap": av.get("VAR_DIGITAL_GAP", 0.5),
        "price_sens": av.get("VAR_PRICE_SENS", 0.5),
        "entrepreneurial": av.get("VAR_ENTREPRENEURIAL", 0.5),
        "trust_tolerance": av.get("VAR_TRUST_TOLERANCE", 0.5),
        "burnout": av.get("VAR_BURNOUT", 0.5),
        "novelty": av.get("VAR_NOVELTY", 0.5),
        "creativity": av.get("VAR_CREATIVITY", 0.5),
        "soc_anx": av.get("VAR_SOC_ANX", 0.5),
        "lifesat": av.get("VAR_LIFESAT", 0.5),
        "attention": av.get("VAR_NFC", 0.5),
    }

    weights = ad.get("weights", {})
    relevance = sum(
        vars_map.get(var, 0.5) * wt
        for var, wt in weights.items()
        if var in vars_map
    )
    total_w = sum(weights.values()) if weights else 1.0
    if total_w > 0:
        relevance /= total_w
    relevance = clamp(relevance)

    # CTR base simulado con ruido
    ctr = relevance * (0.65 + av.get("VAR_IMPULSE", 0.5) * 0.15)
    ctr = clamp(ctr)

    # Decisión de clic
    clicks = "high" if ctr > 0.65 else "medium" if ctr > 0.50 else "low"

    return {"relevance": round(relevance, 3), "ctr": round(ctr, 3), "clicks": clicks}


def calculate_landing_score(av, landing):
    """Evalúa una landing page para un avatar."""
    vars_map = {
        "open_ai": av.get("VAR_OPEN_AI", 0.5),
        "time_pressure": av.get("VAR_TIME_PRESSURE", 0.5),
        "digital_gap": av.get("VAR_DIGITAL_GAP", 0.5),
        "price_sens": av.get("VAR_PRICE_SENS", 0.5),
        "entrepreneurial": av.get("VAR_ENTREPRENEURIAL", 0.5),
        "trust_tolerance": av.get("VAR_TRUST_TOLERANCE", 0.5),
        "decision_speed": av.get("VAR_DECISION_SPEED", 0.5),
        "burnout": av.get("VAR_BURNOUT", 0.5),
        "soc_anx": av.get("VAR_SOC_ANX", 0.5),
        "lifesat": av.get("VAR_LIFESAT", 0.5),
    }

    weights = landing.get("weights", {})
    fit = sum(
        vars_map.get(var, 0.5) * wt
        for var, wt in weights.items()
        if var in vars_map
    )
    total_w = sum(weights.values()) if weights else 1.0
    if total_w > 0:
        fit /= total_w
    fit = clamp(fit)

    conversion = fit * 0.70 + av.get("VAR_DECISION_SPEED", 0.5) * 0.30
    conversion = clamp(conversion)

    return {"fit": round(fit, 3), "conversion_score": round(conversion, 3)}


def load_avatars(personas_dir):
    avatars = []
    for folder in ["ideales", "intermedios", "border_cases"]:
        fp = Path(personas_dir) / folder
        if fp.exists():
            for f in sorted(fp.glob("*_*.json")):
                if "_prompt" not in f.name:
                    with open(f, encoding="utf-8") as fh:
                        avatars.append(json.load(fh))
    return sorted(avatars, key=lambda x: x.get("_avatar_id", "000"))


def generate_html_report(ad_results, landing_results, ads, landings):
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Marketing Simulation Report</title><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f7fafc;color:#2d3748}}
.container{{max-width:1200px;margin:0 auto;padding:2rem}}
.header{{background:linear-gradient(135deg,#1a365d,#2c5282);color:white;padding:2rem;border-radius:0 0 1rem 1rem;margin-bottom:2rem}}
.header h1{{font-size:1.8rem}}
.card{{background:white;border-radius:.75rem;padding:1.5rem;margin-bottom:1.5rem;box-shadow:0 1px 3px rgba(0,0,0,0.1);border:1px solid #e2e8f0}}
.card h2{{color:#1a365d;font-size:1.25rem;margin-bottom:1rem;border-bottom:2px solid #ed8936;padding-bottom:.5rem}}
.stats-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem}}
.stat-card{{background:#f7fafc;border-radius:.5rem;padding:1rem;text-align:center}}
.stat-value{{font-size:1.8rem;font-weight:700;color:#1a365d}}
.stat-value.success{{color:#38a169}} .stat-value.warning{{color:#d69e2e}} .stat-value.danger{{color:#e53e3e}}
.stat-label{{color:#718096;font-size:.8rem}}
table{{width:100%;border-collapse:collapse;margin-top:1rem}}
th,td{{padding:.6rem;text-align:left;border-bottom:1px solid #e2e8f0}}
th{{background:#f7fafc;font-weight:600;font-size:.85rem}}
tr:hover{{background:#f7fafc}}
.badge{{display:inline-block;padding:.2rem .6rem;border-radius:9999px;font-size:.7rem;font-weight:600}}
.badge-high{{background:#c6f6d5;color:#22543d}}
.badge-medium{{background:#fefcbf;color:#975a16}}
.badge-low{{background:#fed7d7;color:#c53030}}
</style></head><body>
<div class="container"><div class="header"><h1>Marketing Simulation Report</h1>
<p>{datetime.now().strftime('%Y-%m-%d %H:%M')}</p></div>"""

    if ad_results and ads:
        html += """<div class="card"><h2>Ad Performance</h2>
<table><thead><tr><th>ID</th><th>Headline</th><th>CTR Promedio</th><th>High CTR</th><th>Segmento Ideal</th></tr></thead><tbody>"""
        for aid in sorted(ad_results.keys(), key=lambda x: ad_results[x]["avg_ctr"], reverse=True):
            ar = ad_results[aid]
            ad = ads.get(aid, {})
            html += f"""<tr><td><strong>{aid}</strong></td><td>{ad.get('headline','')}</td>
<td>{ar['avg_ctr']:.1%}</td><td><span class="badge badge-{'high' if ar['high_ctr']>0.5 else 'medium'}">{ar['high_ctr']:.0%}</span></td>
<td>{ar.get('best_segment','')}</td></tr>"""
        html += "</tbody></table></div>"

    if landing_results and landings:
        html += """<div class="card"><h2>Landing Page Performance</h2>
<table><thead><tr><th>ID</th><th>Nombre</th><th>Conversion Score</th><th>Fit Promedio</th></tr></thead><tbody>"""
        for lid in sorted(landing_results.keys(), key=lambda x: landing_results[x]["avg_conversion"], reverse=True):
            lr = landing_results[lid]
            landing = landings.get(lid, {})
            html += f"""<tr><td><strong>{lid}</strong></td><td>{landing.get('name','')}</td>
<td><span class="badge badge-{'high' if lr['avg_conversion']>0.6 else 'medium'}">{lr['avg_conversion']:.2f}</span></td>
<td>{lr['avg_fit']:.2f}</td></tr>"""
        html += "</tbody></table></div>"

    html += """<div style="text-align:center;padding:2rem;color:#718096;font-size:.85rem"><p>PSI260 Simulation Engine</p></div></div></body></html>"""
    return html


def main(personas_dir, output_dir, config_path, focus="all"):
    print(f"\n{'='*70}")
    print(f"  MARKETING SIMULATION — Ads + Landing Pages")
    print(f"{'='*70}\n")

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    ads = config.get("ads", {})
    landings = config.get("landings", {})

    avatars = load_avatars(personas_dir)
    print(f"[1] Cargados {len(avatars)} avatares\n")

    ad_results = {}
    landing_results = {}

    if ads and focus in ("all", "ad"):
        print(f"[2] Simulando {len(ads)} ad variants...")
        for aid, ad in ads.items():
            results = [calculate_ad_ctr(av, ad) for av in avatars]
            avg_ctr = sum(r["ctr"] for r in results) / len(results)
            high_ctr = sum(1 for r in results if r["clicks"] == "high") / len(results)
            ad_results[aid] = {
                "avg_ctr": round(avg_ctr, 3),
                "high_ctr": round(high_ctr, 3),
                "best_segment": "N/A",
            }
            print(f"   [{aid}] {ad.get('headline',''):30} CTR: {avg_ctr:.1%}")

    if landings and focus in ("all", "landing"):
        print(f"\n[3] Simulando {len(landings)} landing variants...")
        for lid, landing in landings.items():
            results = [calculate_landing_score(av, landing) for av in avatars]
            avg_conv = sum(r["conversion_score"] for r in results) / len(results)
            avg_fit = sum(r["fit"] for r in results) / len(results)
            landing_results[lid] = {
                "avg_conversion": round(avg_conv, 3),
                "avg_fit": round(avg_fit, 3),
            }
            print(f"   [{lid}] {landing.get('name',''):25} Conv: {avg_conv:.2f} | Fit: {avg_fit:.2f}")

    # HTML report
    html = generate_html_report(ad_results, landing_results, ads, landings)
    report_path = Path(output_dir) / f"marketing_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n✅ Report HTML: {report_path}")

    json_path = Path(output_dir) / f"marketing_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"ad_results": ad_results, "landing_results": landing_results}, f, ensure_ascii=False, indent=2)
    print(f"✅ Resultados JSON: {json_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate marketing assets with PSI260")
    parser.add_argument("--personas", default="./personas")
    parser.add_argument("--config", required=True, help="Path to marketing config JSON")
    parser.add_argument("--output", default="./results")
    parser.add_argument("--focus", choices=["all", "ad", "landing"], default="all")
    args = parser.parse_args()
    main(args.personas, args.output, args.config, args.focus)
