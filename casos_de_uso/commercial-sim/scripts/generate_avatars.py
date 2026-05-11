#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_avatars.py — Genera 30 avatares PSI260 para simulación comercial.
Domain-agnostic: usa config JSON con perfiles IDEAL y BORDER.

Uso:
    python generate_avatars.py --config domain_config.json --output ./personas --seed 42
    python generate_avatars.py --config domain_config.json --output ./personas --only ideales
"""
import json, sys, argparse, random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from generator import generate_avatar, lerp, r3, clamp

ROOT = Path(__file__).parent.parent

GRADIENT_VARS_DEFAULT = [
    "VAR_OPEN_AI", "VAR_TIME_PRESSURE", "VAR_DIGITAL_GAP", "VAR_PRICE_SENS",
    "VAR_DECISION_SPEED", "VAR_ENTREPRENEURIAL", "VAR_TRUST_TOLERANCE",
    "VAR_FREELANCE_RATIO", "VAR_O", "VAR_C", "VAR_E", "VAR_A", "VAR_N",
    "VAR_BURNOUT", "VAR_GRIT",
]


def interpolate_config(ideal_config, border_config, t):
    config = {
        "segment": "intermediate",
        "identity_constraints": {},
        "personality_bounds": {},
        "affinity_targets": {},
        "value_weights_prior": {},
        "domain_vars": {},
        "domain_computed": {},
        "pain_areas": [],
        "wtp_config": ideal_config.get("wtp_config", {"min": 300, "max": 1800}),
    }

    ib = ideal_config.get("personality_bounds", {})
    bb = border_config.get("personality_bounds", {})
    for k in set(list(ib.keys()) + list(bb.keys())):
        i_lo, i_hi = ib.get(k, [0.3, 0.7])
        b_lo, b_hi = bb.get(k, [0.3, 0.7])
        config["personality_bounds"][k] = [
            r3(lerp(i_lo, b_lo, t)),
            r3(lerp(i_hi, b_hi, t)),
        ]

    ia = ideal_config.get("affinity_targets", {})
    ba = border_config.get("affinity_targets", {})
    for k in set(list(ia.keys()) + list(ba.keys())):
        i_t = ia.get(k, {}).get("target", 0.5)
        b_t = ba.get(k, {}).get("target", 0.5)
        i_w = ia.get(k, {}).get("weight", 1.0)
        b_w = ba.get(k, {}).get("weight", 1.0)
        config["affinity_targets"][k] = {
            "target": r3(lerp(i_t, b_t, t)),
            "weight": r3(lerp(i_w, b_w, t)),
        }

    iv = ideal_config.get("value_weights_prior", {})
    bv = border_config.get("value_weights_prior", {})
    for k in set(list(iv.keys()) + list(bv.keys())):
        config["value_weights_prior"][k] = r3(lerp(iv.get(k, 0.10), bv.get(k, 0.10), t))

    i_age = ideal_config["identity_constraints"].get("VAR_AGE", [35, 50])
    b_age = border_config["identity_constraints"].get("VAR_AGE", [50, 65])
    config["identity_constraints"]["VAR_AGE"] = [
        int(lerp(i_age[0], b_age[0], t)),
        int(lerp(i_age[1], b_age[1], t)),
    ]

    i_ses = ideal_config["identity_constraints"].get("VAR_SES_CURRENT", [4.0, 5.5])
    b_ses = border_config["identity_constraints"].get("VAR_SES_CURRENT", [3.5, 4.5])
    config["identity_constraints"]["VAR_SES_CURRENT"] = [
        r3(lerp(i_ses[0], b_ses[0], t)),
        r3(lerp(i_ses[1], b_ses[1], t)),
    ]

    # Interpolate domain_vars
    idv = ideal_config.get("domain_vars", {})
    bdv = border_config.get("domain_vars", {})
    for k in set(list(idv.keys()) + list(bdv.keys())):
        i_d = idv.get(k, {})
        b_d = bdv.get(k, {})
        if i_d.get("type") in (None, "continuous") and b_d.get("type") in (None, "continuous"):
            i_mu = i_d.get("mu", 0.5)
            b_mu = b_d.get("mu", 0.5)
            i_sigma = i_d.get("sigma", 0.15)
            b_sigma = b_d.get("sigma", 0.15)
            config["domain_vars"][k] = {
                "mu": r3(lerp(i_mu, b_mu, t)),
                "sigma": r3(lerp(i_sigma, b_sigma, t)),
            }
        elif i_d.get("type") in (None, "continuous"):
            config["domain_vars"][k] = i_d
        elif b_d.get("type") in (None, "continuous"):
            config["domain_vars"][k] = b_d
        else:
            config["domain_vars"][k] = idv.get(k) or bdv.get(k)

    # Interpolate pain areas
    ipa = {p.get("label"): p for p in ideal_config.get("pain_areas", [])}
    bpa = {p.get("label"): p for p in border_config.get("pain_areas", [])}
    all_pain = list({**ipa, **bpa}.values())
    for p in all_pain:
        p_threshold = ipa.get(p["label"], {}).get("threshold", 0.6)
        b_threshold = bpa.get(p["label"], {}).get("threshold", 0.6)
        p["threshold"] = r3(lerp(p_threshold, b_threshold, t))
    config["pain_areas"] = all_pain

    return config


def save_avatar(avatar, folder, avatar_id):
    name = avatar.get("VAR_NAME", "unknown").lower().replace(" ", "_")
    name = name.translate(str.maketrans("áéíóúñ", "aeioun"))
    filepath = folder / f"{avatar_id}_{name}.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(avatar, f, ensure_ascii=False, indent=2)
    return filepath


def load_avatars(folder):
    avatars = []
    for f in sorted(folder.glob("*[0-9][0-9][0-9]_*.json")):
        if "_prompt" not in f.name:
            with open(f, encoding="utf-8") as fh:
                avatars.append(json.load(fh))
    return avatars


def generate_all(config_path, output_dir, seed=42, only=None):
    random.seed(seed)

    with open(config_path, "r", encoding="utf-8") as f:
        full_config = json.load(f)

    domain_name = full_config.get("domain_name", "Comercial")
    ideal_config = full_config.get("ideal", full_config)
    border_config = full_config.get("border", full_config)
    gradient_vars = full_config.get("gradient_vars", GRADIENT_VARS_DEFAULT)

    print(f"\n{'='*60}")
    print(f"  PSI260 Avatar Generator — {domain_name}")
    print(f"  Seed: {seed}")
    print(f"{'='*60}\n")

    output_dir = Path(output_dir)
    ideales_dir = output_dir / "ideales"
    intermedios_dir = output_dir / "intermedios"
    borders_dir = output_dir / "border_cases"
    ideales_dir.mkdir(parents=True, exist_ok=True)
    intermedios_dir.mkdir(parents=True, exist_ok=True)
    borders_dir.mkdir(parents=True, exist_ok=True)

    ideal_config_full = dict(ideal_config)
    ideal_config_full["segment"] = "ideal"

    border_config_full = dict(border_config)
    border_config_full["segment"] = "border"

    ideal_avatars = []
    border_avatars = []
    inter_avatars = []

    # ── IDEALS 001-008 ──
    if only in (None, "ideales"):
        print("[IDEAL] Generating (001-008)...")
        for i in range(8):
            av_id = f"{i+1:03d}"
            av = generate_avatar(ideal_config_full, avatar_id=av_id, seed=seed + i)
            ideal_avatars.append(av)
            save_avatar(av, ideales_dir, av_id)
            print(f"   {av_id} -> {av.get('VAR_NAME','?')}, {av.get('VAR_AGE','?')}a")
            for kv in full_config.get("display_vars", ["VAR_OPEN_AI", "VAR_ENTREPRENEURIAL"]):
                if kv in av:
                    print(f"        {kv}={av[kv]:.2f}", end=" | ")
            print()

    # ── BORDERS 023-030 ──
    if only in (None, "border_cases"):
        print("\n[BORDER] Generating (023-030)...")
        for i in range(8):
            av_id = f"{i+23:03d}"
            av = generate_avatar(border_config_full, avatar_id=av_id, seed=seed + 100 + i)
            border_avatars.append(av)
            save_avatar(av, borders_dir, av_id)
            print(f"   {av_id} -> {av.get('VAR_NAME','?')}, {av.get('VAR_AGE','?')}a")
            for kv in full_config.get("display_vars", ["VAR_OPEN_AI", "VAR_ENTREPRENEURIAL"]):
                if kv in av:
                    print(f"        {kv}={av[kv]:.2f}", end=" | ")
            print()

    # ── INTERMEDIATES 009-022 ──
    if only in (None, "intermedios"):
        if not ideal_avatars:
            ideal_avatars = load_avatars(ideales_dir)
        if not border_avatars:
            border_avatars = load_avatars(borders_dir)

        if not ideal_avatars or not border_avatars:
            print("ERROR: Need ideals and borders first. Run without --only.")
            return

        print("\n[INTER] Generating (009-022) via interpolation...")
        n_steps = 14
        for i in range(n_steps):
            t = (i + 1) / (n_steps + 1)
            av_id = f"{i+9:03d}"
            inter_config = interpolate_config(ideal_config, border_config, t)
            inter_config["segment"] = "intermediate"
            av = generate_avatar(inter_config, avatar_id=av_id, seed=seed + 50 + i)
            inter_avatars.append(av)
            save_avatar(av, intermedios_dir, av_id)
            print(f"   {av_id} (t={t:.2f}) -> {av.get('VAR_NAME','?')}, {av.get('VAR_AGE','?')}a")
            for kv in full_config.get("display_vars", ["VAR_OPEN_AI", "VAR_ENTREPRENEURIAL"]):
                if kv in av:
                    print(f"        {kv}={av[kv]:.2f}", end=" | ")
            print()

    # ── SUMMARY ──
    total = len(ideal_avatars) + len(inter_avatars) + len(border_avatars)
    var_names = list(set(full_config.get("display_vars", [])))
    display_data = {}
    for seg_name, seg_avs in [("ideales", ideal_avatars), ("intermedios", inter_avatars), ("borders", border_avatars)]:
        if seg_avs:
            display_data[seg_name] = {
                "count": len(seg_avs),
                "avg_" + v: round(sum(a.get(v, 0) for a in seg_avs) / len(seg_avs), 3)
                for v in var_names
            }

    print(f"\n{'='*60}")
    print(f"  OK Generation complete")
    print(f"  Ideales:     {len(ideal_avatars):2d}  -> personas/ideales/")
    print(f"  Intermedios: {len(inter_avatars):2d}  -> personas/intermedios/")
    print(f"  Borders:     {len(border_avatars):2d}  -> personas/border_cases/")
    print(f"  TOTAL:       {total:2d}")
    print(f"{'='*60}\n")

    meta = {
        "domain": domain_name,
        "generated_at": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "seed": seed,
        "total": total,
        "segments": {
            "ideales":     {"count": len(ideal_avatars),  "ids": "001-008"},
            "intermedios": {"count": len(inter_avatars),  "ids": "009-022"},
            "borders":     {"count": len(border_avatars), "ids": "023-030"},
        },
        "averages": display_data,
    }
    with open(output_dir / "cohort_meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"  Metadata -> personas/cohort_meta.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate PSI260 avatars for any vertical")
    parser.add_argument("--config", required=True, help="Path to domain_config.json")
    parser.add_argument("--output", default="./personas", help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--only", choices=["ideales", "border_cases", "intermedios"],
                        help="Generate only one segment")
    args = parser.parse_args()
    generate_all(args.config, args.output, args.seed, args.only)
