#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
simulate_pitches.py — Simula N variantes de pitch con avatares PSI260.
Domain-agnostic: las variantes y pesos vienen del config.

Uso:
    python simulate_pitches.py --personas ./personas --pitches pitches.json --output ./results
    python simulate_pitches.py --personas ./personas --pitches pitches.json --output ./results --verbose
"""
import json, sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from generator import clamp

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")


def calculate_pitch_engagement(av, pitch_id, pitch):
    """Calcula engagement para un avatar + pitch específico."""
    vars_map = {k: av.get(k, 0.5) for k in [
        "VAR_OPEN_AI", "VAR_TIME_PRESSURE", "VAR_PRICE_SENS", "VAR_DECISION_SPEED",
        "VAR_ENTREPRENEURIAL", "VAR_TRUST_TOLERANCE", "VAR_FREELANCE_RATIO",
        "VAR_BURNOUT", "VAR_DIGITAL_GAP", "VAR_SOC_ANX",
    ]}
    wtp = av.get("VAR_WTP_BASE", 1000)

    # Calcular relevance con pesos específicos del pitch
    weights = pitch.get("weights", {})
    relevance = sum(
        vars_map.get(var, 0.5) * wt
        for var, wt in weights.items()
        if var in vars_map
    )
    # Normalizar si hay weights
    total_w = sum(weights.values()) if weights else 1.0
    if total_w > 0:
        relevance /= total_w
    relevance = clamp(relevance)

    # Score de conversión base
    base_conversion = (
        vars_map["VAR_DECISION_SPEED"] * 0.30 +
        vars_map["VAR_TRUST_TOLERANCE"] * 0.25 +
        (1 - vars_map["VAR_SOC_ANX"]) * 0.20 +
        vars_map["VAR_OPEN_AI"] * 0.15 +
        (1 - vars_map["VAR_DIGITAL_GAP"]) * 0.10
    )

    # Modificador de conversión específico del pitch
    conv_mod = pitch.get("conversion_modifier", {})
    conversion_modifier = 1.0
    for var, effect in conv_mod.items():
        if var in vars_map:
            conversion_modifier += (vars_map[var] - 0.5) * effect

    conversion_score = clamp(base_conversion * conversion_modifier)

    # Engagement global
    engagement_score = relevance * 0.45 + conversion_score * 0.55

    # Decisión
    decision_speed = vars_map["VAR_DECISION_SPEED"]
    decision = "decline"
    urgency = None
    if engagement_score > 0.70 and decision_speed > 0.60:
        decision = "accept"
        urgency = "high"
    elif engagement_score > 0.55 and decision_speed > 0.45:
        decision = "accept"
        urgency = "medium"
    elif engagement_score > 0.45:
        decision = "conditional"
        urgency = "low"

    # WTP ajustado
    wtp_modifier = pitch.get("wtp_modifier", 1.0)
    adjusted_wtp = int(wtp * wtp_modifier)

    # Razones
    reasons = []
    if vars_map["VAR_OPEN_AI"] > 0.70:
        reasons.append("Alta apertura a IA")
    if vars_map["VAR_ENTREPRENEURIAL"] > 0.70:
        reasons.append("Alta orientación empresarial")
    if vars_map["VAR_DECISION_SPEED"] > 0.65:
        reasons.append("Decisión rápida")
    if vars_map["VAR_TIME_PRESSURE"] > 0.70:
        reasons.append("Alta presión de tiempo")

    return {
        "pitch_id": pitch_id,
        "pitch_name": pitch.get("name", ""),
        "engagement_score": round(engagement_score, 3),
        "relevance": round(relevance, 3),
        "conversion_score": round(conversion_score, 3),
        "decision": decision,
        "urgency": urgency,
        "adjusted_wtp": adjusted_wtp,
        "reasons": reasons[:4],
    }


def select_best_pitch(pitch_results):
    accepts = [p for p in pitch_results if p["decision"] == "accept"]
    if accepts:
        best = max(accepts, key=lambda x: x["engagement_score"])
        return {"winner": best["pitch_id"], "confidence": best["engagement_score"], "type": "direct"}
    conditionals = [p for p in pitch_results if p["decision"] == "conditional"]
    if conditionals:
        best = max(conditionals, key=lambda x: x["engagement_score"])
        return {"winner": best["pitch_id"], "confidence": best["engagement_score"], "type": "nurture"}
    return {"winner": "ninguno", "confidence": 0, "type": "none"}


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


def generate_html_report(results, pitch_stats, hypotheses, pitches):
    total = len(results)
    best_pitch = pitch_stats.get("best_pitch", "?")
    avg_wtp = pitch_stats.get("avg_wtp", 0)

    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Pitch Simulation Report</title><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f7fafc;color:#2d3748}}
.container{{max-width:1400px;margin:0 auto;padding:2rem}}
.header{{background:linear-gradient(135deg,#1a365d,#2c5282);color:white;padding:2.5rem 2rem;border-radius:0 0 1rem 1rem;margin-bottom:2rem}}
.header h1{{font-size:2rem;margin-bottom:0.5rem}}
.card{{background:white;border-radius:.75rem;padding:1.5rem;margin-bottom:1.5rem;box-shadow:0 1px 3px rgba(0,0,0,0.1);border:1px solid #e2e8f0}}
.card h2{{color:#1a365d;font-size:1.25rem;margin-bottom:1rem;padding-bottom:.5rem;border-bottom:2px solid #ed8936}}
.stats-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}}
.stat-card{{background:#f7fafc;border-radius:.5rem;padding:1rem;text-align:center}}
.stat-value{{font-size:2rem;font-weight:700;color:#1a365d}}
.stat-value.success{{color:#38a169}} .stat-value.warning{{color:#d69e2e}} .stat-value.danger{{color:#e53e3e}}
.stat-label{{color:#718096;font-size:.8rem;margin-top:.25rem}}
table{{width:100%;border-collapse:collapse;margin-top:1rem}}
th,td{{padding:.6rem;text-align:left;border-bottom:1px solid #e2e8f0}}
th{{background:#f7fafc;font-weight:600;font-size:.85rem}}
tr:hover{{background:#f7fafc}}
.badge{{display:inline-block;padding:.2rem .6rem;border-radius:9999px;font-size:.7rem;font-weight:600}}
.badge-accept{{background:#c6f6d5;color:#22543d}}
.badge-conditional{{background:#fefcbf;color:#975a16}}
.badge-decline{{background:#fed7d7;color:#c53030}}
.pitch-cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:1rem;margin-top:1rem}}
.pitch-card{{background:#f7fafc;border-radius:.5rem;padding:1rem;border-left:4px solid #ed8936}}
.pitch-card h4{{color:#1a365d;margin-bottom:.5rem}}
.pitch-metrics{{display:flex;gap:1rem;font-size:.85rem;color:#718096}}
.hypothesis-item{{background:#f7fafc;border-radius:.5rem;padding:1rem;margin-bottom:.75rem;border-left:4px solid #ed8936}}
.hypothesis-item.validated{{border-left-color:#38a169}}
.hypothesis-item.rejected{{border-left-color:#e53e3e}}
.hypothesis-title{{font-weight:700;margin-bottom:.5rem}}
.hypothesis-desc{{font-size:.9rem;color:#718096;margin-bottom:.5rem}}
.progress-bar{{height:6px;background:#e2e8f0;border-radius:3px;overflow:hidden;margin:.5rem 0}}
.progress-fill{{height:100%;border-radius:3px}}
.progress-fill.green{{background:#38a169}}
.progress-fill.yellow{{background:#d69e2e}}
.progress-fill.red{{background:#e53e3e}}
.winner-tag{{background:#ed8936;color:white;padding:.1rem .4rem;border-radius:.25rem;font-size:.75rem;font-weight:700}}
</style></head><body>
<div class="container"><div class="header"><h1>Pitch Simulation Report</h1>
<p class="subtitle">{len(pitches)} Pitch Variants × {total} Avatares | {datetime.now().strftime('%Y-%m-%d %H:%M')}</p></div>

<div class="card"><h2>Resumen Ejecutivo</h2><div class="stats-grid">
<div class="stat-card"><div class="stat-value">{total}</div><div class="stat-label">Avatares</div></div>
<div class="stat-card"><div class="stat-value success">{pitch_stats.get('total_accepts',0)}</div><div class="stat-label">Conversiones</div></div>
<div class="stat-card"><div class="stat-value warning">{pitch_stats.get('total_conditionals',0)}</div><div class="stat-label">Nurture</div></div>
<div class="stat-card"><div class="stat-value">€{avg_wtp}</div><div class="stat-label">WTP Promedio</div></div>
<div class="stat-card"><div class="stat-value accent">{best_pitch}</div><div class="stat-label">Pitch Ganador</div></div>
<div class="stat-card"><div class="stat-value success">{pitch_stats.get('hypotheses_validated',0)}/{len(hypotheses)}</div><div class="stat-label">Hipótesis Validadas</div></div>
</div></div>

<div class="card"><h2>Performance por Pitch</h2><div class="pitch-cards">"""
    for pid, pdata in pitches.items():
        ps = pitch_stats.get(f"pitch_{pid}", {})
        html += f"""<div class="pitch-card"><h4>{pdata.get('name','?')} <span class="winner-tag">{pid}</span></h4>
<p style="font-size:.85rem;color:#718096;margin-bottom:.75rem">{pdata.get('tagline','')}</p>
<div class="pitch-metrics"><span>Interés: {ps.get('avg_interest',0):.2f}</span>
<span>Conversión: {ps.get('conversion_rate',0):.0%}</span><span>WTP: €{ps.get('avg_wtp',0)}</span></div>
<div class="progress-bar"><div class="progress-fill {'green' if ps.get('conversion_rate',0)>0.4 else 'yellow' if ps.get('conversion_rate',0)>0.25 else 'red'}" style="width:{ps.get('conversion_rate',0)*100}%"></div></div></div>"""
    html += """</div></div>"""

    if hypotheses:
        html += """<div class="card"><h2>Validación de Hipótesis</h2>"""
        for h in hypotheses:
            sc = "validated" if h.get("validated") else "rejected"
            rt = "✓" if h.get("validated") else "✗"
            html += f"""<div class="hypothesis-item {sc}"><div class="hypothesis-title">{h.get('id','?')}: {rt} <span class="badge badge-{'accept' if h.get('validated') else 'decline'}">{'VALIDADA' if h.get('validated') else 'RECHAZADA'}</span></div>
<div class="hypothesis-desc">{h.get('description','')}</div></div>"""
        html += "</div>"

    html += """<div class="card"><h2>Resultados por Avatar</h2><table><thead><tr><th>ID</th><th>Nombre</th><th>Segmento</th><th>Best Pitch</th><th>Tipo</th><th>WTP</th></tr></thead><tbody>"""
    for r in results:
        bp = r.get("best_pitch", {})
        html += f"""<tr><td>{r.get('avatar_id','')}</td><td>{r.get('name','')}</td><td>{r.get('segment','')}</td>
<td><span class="badge badge-{'accept' if bp.get('type')=='direct' else 'conditional'}">{bp.get('winner','?')}</span></td>
<td>{'Direct' if bp.get('type')=='direct' else 'Nurture' if bp.get('type')=='nurture' else 'None'}</td>
<td>€{r.get('avg_wtp',0)}</td></tr>"""
    html += """</tbody></table></div>
<div style="text-align:center;padding:2rem;color:#718096;font-size:.85rem"><p>PSI260 Simulation Engine</p></div></div></body></html>"""
    return html


def main(personas_dir, output_dir, pitches_path, verbose=False):
    print(f"\n{'='*70}")
    print(f"  PITCH SIMULATION — Variants × Avatares PSI260")
    print(f"{'='*70}\n")

    with open(pitches_path, "r", encoding="utf-8") as f:
        pitches_data = json.load(f)

    pitches = pitches_data.get("pitches", pitches_data)
    hypotheses = pitches_data.get("hypotheses", [])

    avatars = load_avatars(personas_dir)
    print(f"[1] Cargados {len(avatars)} avatares, {len(pitches)} pitch variants\n")

    results = []
    for av in avatars:
        avatar_id = av.get("_avatar_id", "000")
        segment = av.get("_segment", "unknown")
        name = av.get("VAR_NAME", "Unknown")

        pitch_results = []
        for pid, pitch in pitches.items():
            eng = calculate_pitch_engagement(av, pid, pitch)
            pitch_results.append(eng)

        best_pitch = select_best_pitch(pitch_results)

        accepted = [p for p in pitch_results if p["decision"] == "accept"]
        avg_wtp = sum(p["adjusted_wtp"] for p in accepted) // len(accepted) if accepted else av.get("VAR_WTP_BASE", 1000)

        results.append({
            "avatar_id": avatar_id, "segment": segment, "name": name,
            "pitch_results": pitch_results, "best_pitch": best_pitch, "avg_wtp": avg_wtp,
        })

        if verbose:
            scores = " ".join(f"{p['pitch_id']}:{p['engagement_score']:.2f}" for p in pitch_results)
            print(f"   [{avatar_id}] {name:20} | Best: {best_pitch['winner']} ({best_pitch['type']}) | {scores}")

    # Aggregated stats
    pitch_stats = {}
    for pid in pitches:
        pid_idx = list(pitches.keys()).index(pid)
        prs = [r["pitch_results"][pid_idx] for r in results]

        avg_interest = sum(p["engagement_score"] for p in prs) / len(prs)
        accepts = sum(1 for p in prs if p["decision"] == "accept")
        conditionals = sum(1 for p in prs if p["decision"] == "conditional")
        conv_rate = accepts / len(prs)
        avg_wtp_p = sum(p["adjusted_wtp"] for p in prs if p["decision"] == "accept") / max(accepts, 1)

        pitch_stats[f"pitch_{pid}"] = {
            "avg_interest": avg_interest, "accepts": accepts,
            "conditionals": conditionals, "conversion_rate": conv_rate,
            "avg_wtp": int(avg_wtp_p),
        }
        print(f"   [{pid}] {pitches[pid].get('name','?'):20} | Interest: {avg_interest:.2f} | Conv: {conv_rate:.0%} | WTP: €{int(avg_wtp_p)}")

    total_accepts = sum(1 for r in results if r["best_pitch"]["type"] == "direct")
    total_conditionals = sum(1 for r in results if r["best_pitch"]["type"] == "nurture")
    avg_wtp_all = sum(r["avg_wtp"] for r in results) / len(results)
    best_pitch_id = max(pitch_stats.items(), key=lambda x: x[1]["accepts"])[0].replace("pitch_", "")

    pitch_stats["total_accepts"] = total_accepts
    pitch_stats["total_conditionals"] = total_conditionals
    pitch_stats["avg_wtp"] = int(avg_wtp_all)
    pitch_stats["best_pitch"] = pitches.get(best_pitch_id, {}).get("name", best_pitch_id)
    pitch_stats["hypotheses_validated"] = sum(1 for h in hypotheses if h.get("validated"))

    print(f"\n[2] GLOBALES:")
    print(f"   Conversiones Directas: {total_accepts} ({total_accepts/len(results):.0%})")
    print(f"   Nurture: {total_conditionals} ({total_conditionals/len(results):.0%})")
    print(f"   WTP Promedio: €{int(avg_wtp_all)}")

    # HTML report
    html = generate_html_report(results, pitch_stats, hypotheses, pitches)
    report_path = Path(output_dir) / f"pitch_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n✅ Report HTML: {report_path}")

    json_path = Path(output_dir) / f"pitch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"metadata": {"n_avatares": len(avatars), "n_pitches": len(pitches)},
                    "results": results, "pitch_stats": pitch_stats,}, f, ensure_ascii=False, indent=2)
    print(f"✅ Resultados JSON: {json_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Simulate pitch variants with PSI260 avatars")
    parser.add_argument("--personas", default="./personas")
    parser.add_argument("--pitches", required=True, help="Path to pitches JSON")
    parser.add_argument("--output", default="./results")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()
    main(args.personas, args.output, args.pitches, args.verbose)
