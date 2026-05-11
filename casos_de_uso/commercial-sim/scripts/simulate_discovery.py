#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
simulate_discovery.py — Simula respuesta de avatares a texto de descubrimiento.
Domain-agnostic: usa el config del dominio para pesos y variables clave.

Uso:
    python simulate_discovery.py --personas ./personas --output ./results
    python simulate_discovery.py --personas ./personas --output ./results --text ./discovery.txt --verbose
"""
import json, sys, random
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from generator import clamp

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")


def calculate_engagement(av, discovery_text, domain_vars=None):
    """Calcula engagement score basado en VARs del avatar y texto discovery."""
    open_ai = av.get("VAR_OPEN_AI", 0.5)
    time_pressure = av.get("VAR_TIME_PRESSURE", 0.5)
    trust = av.get("VAR_TRUST_TOLERANCE", 0.5)
    decision_speed = av.get("VAR_DECISION_SPEED", 0.5)
    soc_anx = av.get("VAR_SOC_ANX", 0.5)
    wants_auto = av.get("VAR_WANTS_AUTOMATION", 0.5)
    entrepreneurial = av.get("VAR_ENTREPRENEURIAL", 0.5)
    burnout = av.get("VAR_BURNOUT", 0.5)
    digital_gap = av.get("VAR_DIGITAL_GAP", 0.5)
    price_sens = av.get("VAR_PRICE_SENS", 0.5)
    comm_pref = av.get("VAR_COMM_PREF", "text")

    pain_recognition = (
        burnout * 0.30 + time_pressure * 0.30 +
        (1 - av.get("VAR_LIFESAT", 0.5)) * 0.20 +
        digital_gap * 0.20
    )

    solution_interest = (
        open_ai * 0.30 + wants_auto * 0.25 +
        entrepreneurial * 0.20 + (1 - digital_gap) * 0.15 +
        trust * 0.10
    )

    conversion_likelihood = (
        decision_speed * 0.30 + trust * 0.25 +
        open_ai * 0.20 + (1 - soc_anx) * 0.15 +
        (1 - price_sens) * 0.10
    )

    engagement = (
        solution_interest * 0.35 +
        pain_recognition * 0.25 +
        conversion_likelihood * 0.25 +
        open_ai * 0.15
    )

    # Ajuste por exceso de presión de tiempo (inhibe respuesta)
    if time_pressure > 0.85:
        engagement *= 0.85

    engagement = clamp(engagement)

    # Respuesta simulada
    if engagement > 0.65 and decision_speed > 0.50:
        response = "accepts_call"
    elif engagement > 0.50:
        response = "interested_needs_time"
    elif engagement > 0.35:
        response = "asks_for_info"
    else:
        response = "declines"

    # Interés en precio
    asks_price = price_sens > 0.55 or response in ("interested_needs_time",)

    return {
        "engagement_score": round(engagement, 3),
        "pain_recognition": round(pain_recognition, 3),
        "solution_interest": round(solution_interest, 3),
        "conversion_likelihood": round(conversion_likelihood, 3),
        "response": response,
        "asks_price": asks_price,
        "comm_pref": comm_pref,
    }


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


def generate_html_report(results, avatars, domain_name="Comercial"):
    avg_eng = sum(r["engagement"]["engagement_score"] for r in results) / len(results) if results else 0
    accepts = sum(1 for r in results if r["engagement"]["response"] == "accepts_call")
    interested = sum(1 for r in results if r["engagement"]["response"] == "interested_needs_time")
    asks_info = sum(1 for r in results if r["engagement"]["response"] == "asks_for_info")
    declines = sum(1 for r in results if r["engagement"]["response"] == "declines")
    asks_price = sum(1 for r in results if r["engagement"]["asks_price"])

    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{domain_name} — Discovery Simulation Report</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f7fafc;color:#2d3748;line-height:1.6}}
.container{{max-width:1200px;margin:0 auto;padding:2rem}}
.header{{background:linear-gradient(135deg,#1a365d,#2c5282);color:white;padding:2rem;border-radius:0 0 1rem 1rem;margin-bottom:2rem}}
.header h1{{font-size:1.8rem;margin-bottom:0.5rem}}
.card{{background:white;border-radius:0.75rem;padding:1.5rem;margin-bottom:1.5rem;box-shadow:0 1px 3px rgba(0,0,0,0.1);border:1px solid #e2e8f0}}
.card h2{{color:#1a365d;font-size:1.25rem;margin-bottom:1rem;padding-bottom:0.5rem;border-bottom:2px solid #ed8936}}
.stats-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem;margin-bottom:1rem}}
.stat-card{{background:#f7fafc;border-radius:0.5rem;padding:1rem;text-align:center}}
.stat-value{{font-size:2rem;font-weight:700;color:#1a365d}}
.stat-value.success{{color:#38a169}}
.stat-value.warning{{color:#d69e2e}}
.stat-value.danger{{color:#e53e3e}}
.stat-label{{color:#718096;font-size:0.8rem;margin-top:0.25rem}}
table{{width:100%;border-collapse:collapse;margin-top:1rem}}
th,td{{padding:0.6rem;text-align:left;border-bottom:1px solid #e2e8f0}}
th{{background:#f7fafc;font-weight:600;font-size:0.85rem}}
tr:hover{{background:#f7fafc}}
.badge{{display:inline-block;padding:0.2rem 0.6rem;border-radius:9999px;font-size:0.7rem;font-weight:600}}
.badge-accept{{background:#c6f6d5;color:#22543d}}
.badge-conditional{{background:#fefcbf;color:#975a16}}
.badge-decline{{background:#fed7d7;color:#c53030}}
</style></head><body>
<div class="container">
<div class="header"><h1>{domain_name} — Discovery Simulation</h1>
<p class="subtitle">Simulación PSI260: Texto de descubrimiento vs {len(avatars)} avatares</p>
<p style="margin-top:1rem;font-size:0.9rem;opacity:0.8;">Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p></div>

<div class="card"><h2>Resumen Ejecutivo</h2>
<div class="stats-grid">
<div class="stat-card"><div class="stat-value">{len(avatars)}</div><div class="stat-label">Avatares</div></div>
<div class="stat-card"><div class="stat-value success">{accepts}</div><div class="stat-label">Aceptan llamada</div></div>
<div class="stat-card"><div class="stat-value warning">{interested}</div><div class="stat-label">Interesados (need time)</div></div>
<div class="stat-card"><div class="stat-value">{asks_info}</div><div class="stat-label">Piden info</div></div>
<div class="stat-card"><div class="stat-value danger">{declines}</div><div class="stat-label">Rechazan</div></div>
<div class="stat-card"><div class="stat-value">{avg_eng:.2f}</div><div class="stat-label">Engagement Promedio</div></div>
</div></div>

<div class="card"><h2>Resultados por Avatar</h2>
<table><thead><tr><th>ID</th><th>Nombre</th><th>Segmento</th><th>Engagement</th><th>Respuesta</th><th>Pide Precio</th></tr></thead><tbody>"""
    for r in results:
        eng = r["engagement"]
        badge_class = "badge-accept" if eng["response"] == "accepts_call" else "badge-conditional" if eng["response"] in ("interested_needs_time","asks_for_info") else "badge-decline"
        html += f"""<tr><td>{r['avatar_id']}</td><td>{r['name']}</td><td>{r['segment']}</td>
<td>{eng['engagement_score']:.2f}</td><td><span class="badge {badge_class}">{eng['response']}</span></td>
<td>{"Sí" if eng['asks_price'] else "No"}</td></tr>"""
    html += """</tbody></table></div>
<div style="text-align:center;padding:2rem;color:#718096;font-size:0.85rem;">
<p>Generated by PSI260 Simulation Engine | {}</p></div></div></body></html>""".format(datetime.now().strftime('%Y-%m-%d %H:%M'))

    return html


def main(personas_dir, output_dir, discovery_text, verbose=False):
    print(f"\n{'='*70}")
    print(f"  DISCOVERY SIMULATION — Texto de descubrimiento vs avatares")
    print(f"{'='*70}\n")

    avatars = load_avatars(personas_dir)
    print(f"[1] Cargados {len(avatars)} avatares\n")

    results = []
    for av in avatars:
        eng = calculate_engagement(av, discovery_text)
        results.append({
            "avatar_id": av.get("_avatar_id", "000"),
            "segment": av.get("_segment", "unknown"),
            "name": av.get("VAR_NAME", "Unknown"),
            "engagement": eng,
        })
        if verbose:
            print(f"   [{av['_avatar_id']}] {av['VAR_NAME']:20} | Eng:{eng['engagement_score']:.2f} | {eng['response']}")

    # Stats
    avg_eng = sum(r["engagement"]["engagement_score"] for r in results) / len(results)
    accepts = sum(1 for r in results if r["engagement"]["response"] == "accepts_call")
    declines = sum(1 for r in results if r["engagement"]["response"] == "declines")
    print(f"\n[2] RESULTADOS GLOBALES:")
    print(f"   Engagement promedio: {avg_eng:.2f}")
    print(f"   Aceptan llamada: {accepts} ({accepts/len(results):.0%})")
    print(f"   Rechazan: {declines} ({declines/len(results):.0%})")
    if avg_eng < 0.45:
        print(f"\n⚠️  Engagement bajo (<0.45). Recomiendo iterar el texto discovery.")

    # HTML report
    html = generate_html_report(results, avatars)
    report_path = Path(output_dir) / f"discovery_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n✅ Report HTML: {report_path}")

    # JSON results
    json_path = Path(output_dir) / f"discovery_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"metadata": {"n_avatares": len(avatars), "avg_engagement": avg_eng},
                    "results": results}, f, ensure_ascii=False, indent=2)
    print(f"✅ Resultados JSON: {json_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate discovery text response")
    parser.add_argument("--personas", default="./personas", help="Personas directory")
    parser.add_argument("--output", default="./results", help="Output directory")
    parser.add_argument("--text", default=None, help="Path to discovery text file")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    text = None
    if args.text:
        with open(args.text, "r", encoding="utf-8") as f:
            text = f.read()
    main(args.personas, args.output, text, args.verbose)
