"""
PSI260 Avatar Generator — Domain-Agnostic Commercial Simulation Engine
Generates ~260+ psychographic variables per avatar, configurable for any vertical.
"""
import random
import math
import json
from datetime import datetime
from pathlib import Path

ARCHETYPES = [
    "The Creator", "The Sage", "The Hero", "The Lover",
    "The Mentor", "The Explorer", "The Caregiver", "The Jester",
    "The Rebel", "The Ruler", "The Innocent", "The Magician",
]

GOAL_DOMAINS = [
    "financial_independence", "career_advancement", "family_wellbeing",
    "health_fitness", "personal_growth", "creative_expression",
    "social_connection", "spiritual_growth", "travel_experiences",
    "skill_mastery", "romantic_relationship", "home_stability",
    "community_impact", "education", "entrepreneurship",
]

LIFE_EVENTS = [
    "therapy_started", "new_project_launch", "relationship_start",
    "job_change", "moved_city", "loss_of_loved_one", "promotion",
    "divorce", "new_baby", "health_scare", "burnout_episode",
    "spiritual_awakening", "financial_crisis", "retirement",
]

NAMES_BY_GENDER_NATIONALITY = {
    ("man", "Spanish"):    ["Alejandro", "Carlos", "David", "Diego", "Fernando", "Javier",
                            "Jorge", "José", "Juan", "Luis", "Manuel", "Miguel", "Pablo",
                            "Pedro", "Rafael", "Rubén", "Sergio", "Ignacio", "Andrés"],
    ("woman", "Spanish"):  ["Ana", "Beatriz", "Carmen", "Elena", "Isabel", "Laura", "Lucía",
                            "María", "Marta", "Nuria", "Pilar", "Rosa", "Sandra", "Silvia",
                            "Sofía", "Teresa", "Valentina", "Verónica", "Helena", "Patricia"],
    ("man", "English"):    ["James", "John", "Robert", "Michael", "William", "David",
                            "Richard", "Joseph", "Thomas", "Charles", "Daniel", "Matthew"],
    ("woman", "English"):  ["Mary", "Patricia", "Jennifer", "Linda", "Barbara", "Elizabeth",
                            "Susan", "Jessica", "Sarah", "Karen", "Lisa", "Nancy"],
}

SURNAMES_BY_NATIONALITY = {
    "Spanish":   ["García", "Martínez", "López", "Sánchez", "Pérez", "González", "Rodríguez",
                  "Fernández", "Romero", "Torres", "Álvarez", "Ramírez", "Serrano", "Molina"],
    "English":   ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
                  "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson"],
}

CITIES_BY_NATIONALITY = {
    "Spanish":   ["Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao", "Málaga",
                  "Zaragoza", "Murcia", "Oviedo", "A Coruña"],
    "English":   ["London", "Manchester", "Birmingham", "Edinburgh", "Glasgow",
                  "Liverpool", "Bristol", "Leeds", "Newcastle", "Oxford"],
}


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))

def norm(mu, sigma, lo=0.0, hi=1.0):
    return clamp(random.gauss(mu, sigma), lo, hi)

def beta(alpha, beta_param):
    return random.betavariate(alpha, beta_param)

def dirichlet(k, concentration=1.5):
    gammas = [random.gammavariate(concentration, 1.0) for _ in range(k)]
    total = sum(gammas)
    return [g / total for g in gammas]

def lerp(a, b, t):
    return a + (b - a) * t

def r3(x):
    return round(float(x), 3)

def get_life_stage(age):
    if age < 20:   return "teen"
    if age < 30:   return "young_adult"
    if age < 45:   return "adult"
    if age < 60:   return "midlife"
    return "elder"

def get_career_stage(age):
    if age < 28:   return "explore"
    if age < 38:   return "build"
    if age < 50:   return "advance"
    if age < 60:   return "maintain"
    return "exit"

def generate_name(gender, nationality):
    key = (gender, nationality)
    fallback_key = ("man" if gender == "non-binary" else gender, "Spanish")
    first_names = NAMES_BY_GENDER_NATIONALITY.get(key, NAMES_BY_GENDER_NATIONALITY.get(fallback_key, ["Alex"]))
    surnames = SURNAMES_BY_NATIONALITY.get(nationality, SURNAMES_BY_NATIONALITY["Spanish"])
    return f"{random.choice(first_names)} {random.choice(surnames)}"


def generate_avatar(config: dict, avatar_id: str = "000", seed: int = None) -> dict:
    """Generate a PSI260 avatar with domain-specific variables."""
    if seed is not None:
        random.seed(seed)

    av = {}
    bounds = config.get("personality_bounds", {})
    affinity = config.get("affinity_targets", {})
    id_constraints = config.get("identity_constraints", {})

    # ── IDENTITY ──
    gender_opts = id_constraints.get("VAR_GENDER", ["man", "woman", "man", "woman"])
    nationality_opts = id_constraints.get("VAR_NATIONALITY", ["Spanish", "Spanish", "Spanish"])
    av["VAR_GENDER"]      = random.choice(gender_opts)
    av["VAR_NATIONALITY"] = random.choice(nationality_opts)
    av["VAR_NAME"]        = generate_name(av["VAR_GENDER"], av["VAR_NATIONALITY"])
    av["VAR_LOCATION"]    = random.choice(CITIES_BY_NATIONALITY.get(av["VAR_NATIONALITY"], ["Madrid"]))

    age_range = id_constraints.get("VAR_AGE", [35, 55])
    av["VAR_AGE"]         = random.randint(age_range[0], age_range[1])
    av["VAR_LIFE_STAGE"]  = get_life_stage(av["VAR_AGE"])
    av["VAR_ARCHETYPE"]   = random.choice(ARCHETYPES)
    av["VAR_WORLDVIEW"]   = random.choice(["traditional", "modern", "postmodern"])

    # ── DOMAIN-SPECIFIC IDENTITY ──
    domain_specific = config.get("domain_identity", {})
    for key, opts_list in domain_specific.items():
        if isinstance(opts_list, list):
            av[key] = random.choice(opts_list)
        elif isinstance(opts_list, tuple) and len(opts_list) == 2:
            av[key] = round(random.uniform(opts_list[0], opts_list[1]), 1)

    # ── BIOGRAPHY ──
    av["VAR_MARITAL_STATUS"] = random.choice(["single", "partnered", "married", "divorced", "married"])
    av["VAR_N_CHILDREN"]     = random.choices([0, 1, 2, 3], weights=[0.30, 0.25, 0.35, 0.10])[0]

    edu_opts = id_constraints.get("VAR_EDUCATION_LEVEL", ["degree", "postgrad", "postgrad"])
    av["VAR_EDUCATION_LEVEL"] = random.choice(edu_opts)

    ses_range = id_constraints.get("VAR_SES_CURRENT", [3.5, 5.5])
    av["VAR_SES_CURRENT"]    = round(random.uniform(ses_range[0], ses_range[1]), 1)
    av["VAR_URBAN_RURAL"]    = r3(beta(3, 1.5))

    # ── BIG FIVE ──
    def big5(key, default=(0.30, 0.85)):
        lo, hi = bounds.get(key, default)
        raw = beta(2, 2)
        return r3(clamp(raw * (hi - lo) + lo))

    O = big5("VAR_O"); av["VAR_O"] = O
    C = big5("VAR_C"); av["VAR_C"] = C
    E = big5("VAR_E"); av["VAR_E"] = E
    A = big5("VAR_A"); av["VAR_A"] = A
    N = big5("VAR_N"); av["VAR_N"] = N

    av["VAR_O_IDEAS"]       = r3(norm(O, 0.08))
    av["VAR_O_AESTHETICS"]  = r3(norm(O, 0.08))
    av["VAR_C_ORDER"]       = r3(norm(C, 0.08))
    av["VAR_C_ACHIEVEMENT"] = r3(norm(C, 0.08))
    av["VAR_E_ASSERT"]      = r3(norm((E + A) / 2, 0.07))
    av["VAR_E_WARMTH"]      = r3(norm((E + A) / 2, 0.07))
    av["VAR_A_TRUST"]       = r3(norm(A, 0.08))
    av["VAR_A_COMPLIANCE"]  = r3(norm(A, 0.07))
    av["VAR_N_ANXIETY"]     = r3(norm(N, 0.08))
    av["VAR_N_VULN"]        = r3(norm(N, 0.08))

    # ── SELF-CONCEPT ──
    grit     = r3(clamp(C * 0.50 + norm(0.5, 0.1) * 0.30 + (1 - N) * 0.20))
    resil    = r3(clamp((1 - N) * 0.50 + grit * 0.30 + norm(0.5, 0.1) * 0.20))
    empathy  = r3(clamp(A * 0.60 + E * 0.20 + norm(0.5, 0.1) * 0.20))
    esteem   = r3(clamp((1 - N) * 0.50 + A * 0.30 + norm(0.5, 0.1) * 0.20))
    efficacy = r3(clamp(C * 0.40 + grit * 0.30 + (1 - N) * 0.30))

    def apply_affinity(key, base_val):
        if key in affinity:
            t = affinity[key]["target"]
            w = min(affinity[key]["weight"], 2.0)
            return r3(clamp(lerp(base_val, t, w * 0.20)))
        return base_val

    av["VAR_GRIT"]    = apply_affinity("VAR_GRIT", grit)
    av["VAR_RESIL"]   = resil
    av["VAR_EMPATHY"] = apply_affinity("VAR_EMPATHY", empathy)
    av["VAR_ESTEEM"]  = apply_affinity("VAR_ESTEEM", esteem)
    av["VAR_EFFICACY"]= efficacy
    av["VAR_LOCUS"]   = r3(norm(0.0, 0.30, -1.0, 1.0))
    av["VAR_PERFECT"] = r3(clamp(C * 0.50 + N * 0.30 + norm(0.3, 0.1) * 0.20))
    av["VAR_NFC"]     = r3(clamp(O * 0.70 + norm(0.5, 0.1) * 0.30))
    av["VAR_SENSSEEK"]= r3(clamp(O * 0.40 + (1 - C) * 0.30 + E * 0.30))

    av["VAR_MACH"] = r3(clamp(norm(0.22, 0.09)))
    av["VAR_NARC"] = r3(clamp(norm(0.18, 0.08)))
    av["VAR_PSYC"] = r3(clamp(norm(0.10, 0.05)))

    sec = beta(2.5, 1.5)
    anx = clamp(N * 0.60 + norm(0.3, 0.1) * 0.40)
    avo = clamp((1 - A) * 0.60 + norm(0.2, 0.1) * 0.40)
    tot = sec + anx + avo
    av["VAR_ATT_SEC"] = r3(sec / tot)
    av["VAR_ATT_ANX"] = r3(anx / tot)
    av["VAR_ATT_AVO"] = r3(avo / tot)

    # ── COGNITIVE ──
    av["VAR_COGFLEX"]    = r3(clamp(O * 0.50 + norm(0.5, 0.10) * 0.50))
    av["VAR_CREATIVITY"] = r3(clamp(O * 0.50 + av["VAR_NFC"] * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_RISKTOL"]    = r3(clamp(norm(0.5, 0.15)))
    av["VAR_META"]       = r3(clamp(O * 0.50 + C * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_PLANHORIZON"]= int(max(30, norm(180, 120, 30, 3650)))
    av["VAR_DECSTYL"]    = random.choice(["intuitive", "analytical", "dependent", "avoidant"])
    av["VAR_LEARNMODE"]  = random.choice(["read", "do", "watch", "social"])
    av["VAR_K_DEPTH"]    = r3(clamp(norm(0.60, 0.15)))
    av["VAR_K_BREADTH"]  = r3(clamp(norm(0.55, 0.15)))

    # ── VALUES ──
    val_keys = [
        "VAR_W_FREEDOM", "VAR_W_ACHIEV", "VAR_W_SECUR", "VAR_W_FAMILY",
        "VAR_W_WEALTH", "VAR_W_POWER", "VAR_W_CRTV", "VAR_W_WISDOM",
        "VAR_W_EQUAL", "VAR_W_HEALTH",
    ]
    val_prior = config.get("value_weights_prior", {})
    base_vals = dirichlet(10, concentration=1.5)
    adjustments = [
        O * 0.40, C * 0.50, N * 0.40, A * 0.40,
        0.30, 0.20, O * 0.35, O * 0.30 + C * 0.20, A * 0.30, (1 - N) * 0.30,
    ]
    mixed = [v * 0.70 + adj * 0.30 for v, adj in zip(base_vals, adjustments)]
    total_v = sum(mixed)
    normed = [round(v / total_v, 4) for v in mixed]
    for k, v in zip(val_keys, normed):
        prior = val_prior.get(k)
        av[k] = round(v * 0.60 + prior * 0.40, 4) if prior else v

    av["VAR_MF_CARE"]   = r3(clamp(A * 0.60 + norm(0.4, 0.1) * 0.40))
    av["VAR_MF_FAIR"]   = r3(clamp((A + 1 - av["VAR_MACH"]) / 2 * 0.70 + norm(0.4, 0.1) * 0.30))
    av["VAR_MF_LOYAL"]  = r3(clamp(norm(0.45, 0.12)))
    av["VAR_MF_AUTH"]   = r3(clamp(norm(0.35, 0.12)))
    av["VAR_MF_PURITY"] = r3(clamp(norm(0.30, 0.10)))

    # ── AFFECTIVE STATE ──
    def aff(key, base_val):
        if key in affinity:
            t = affinity[key]["target"]
            w = min(affinity[key]["weight"], 2.0)
            return r3(clamp(lerp(base_val, t, w * 0.25)))
        return r3(clamp(base_val))

    burnout  = aff("VAR_BURNOUT", N * 0.45 + norm(0.35, 0.12) * 0.55)
    lifesat  = aff("VAR_LIFESAT", clamp((1 - burnout) * 0.55 + A * 0.20 + norm(0.4, 0.1) * 0.25))
    fin_anx  = aff("VAR_FIN_ANX", clamp(1 - av["VAR_SES_CURRENT"] / 5 + norm(0.0, 0.10)))

    av["VAR_BURNOUT"]  = burnout
    av["VAR_ANX_STATE"]= r3(clamp(N * 0.60 + norm(0.25, 0.10) * 0.40))
    av["VAR_STRESS"]   = r3(clamp(burnout * 0.50 + av["VAR_ANX_STATE"] * 0.30 + norm(0.3, 0.1) * 0.20))
    av["VAR_DEPRESS"]  = r3(clamp((1 - esteem) * 0.40 + N * 0.40 + norm(0.2, 0.1) * 0.20))
    av["VAR_LIFESAT"]  = lifesat
    av["VAR_FLOW"]     = r3(clamp(C * 0.40 + efficacy * 0.30 + norm(0.4, 0.1) * 0.30))
    av["VAR_EUDB"]     = r3(clamp(lifesat * 0.50 + A * 0.25 + (1 - burnout) * 0.25))
    av["VAR_ALEXI"]    = r3(clamp(N * 0.40 + (1 - O) * 0.30 + norm(0.2, 0.1) * 0.30))
    av["VAR_EMREG"]    = random.choice(["suppress", "reappraise", "ruminate", "accept"])
    av["VAR_VALENCE"]  = r3(clamp(1 - av["VAR_STRESS"] * 0.50 - N * 0.30 + A * 0.20))
    av["VAR_AROUSAL"]  = r3(clamp(E * 0.50 + norm(0.5, 0.1) * 0.50))
    av["VAR_DOMINANCE"]= r3(clamp(av["VAR_LOCUS"] * 0.50 + 0.50 + efficacy * 0.30))

    # ── LIFE CONTEXT ──
    av["VAR_FIN_ANX"]    = fin_anx
    av["VAR_WORK_SAT"]   = r3(clamp(norm(0.50 - burnout * 0.30, 0.15)))
    av["VAR_WORKLOAD"]   = r3(clamp(burnout * 0.60 + norm(0.4, 0.1) * 0.40))
    av["VAR_CAREER_STG"] = get_career_stage(av["VAR_AGE"])
    av["VAR_INC_LEVEL"]  = int(max(600, random.gauss(1400 + av["VAR_SES_CURRENT"] * 380, 500)))
    av["VAR_HOUS_STAB"]  = r3(clamp(av["VAR_SES_CURRENT"] / 5 + norm(0.1, 0.1)))
    av["VAR_ROUTINE"]    = r3(clamp(C * 0.60 + norm(0.4, 0.1) * 0.40))
    av["VAR_LIFE_EVENTS"]= random.sample(LIFE_EVENTS, k=random.randint(0, 3))

    # ── SOCIAL ──
    av["VAR_SOC_BAT"]   = r3(clamp(E * 0.60 + norm(0.5, 0.1) * 0.40))
    av["VAR_NET_QUAL"]  = r3(clamp(A * 0.50 + E * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_INTIMACY"]  = r3(clamp(A * 0.50 + av["VAR_ATT_SEC"] * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_FAM_CLOSE"] = r3(clamp(A * 0.50 + norm(0.5, 0.12) * 0.50))
    av["VAR_LONELY"]    = r3(clamp((1 - av["VAR_INTIMACY"]) * 0.50 + N * 0.30 + norm(0.2, 0.1) * 0.20))
    av["VAR_SOC_ANX"]   = r3(clamp(N * 0.50 + (1 - E) * 0.30 + norm(0.2, 0.1) * 0.20))
    av["VAR_TRUST"]     = r3(clamp(A * 0.50 + av["VAR_ATT_SEC"] * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_COMM_PREF"] = random.choice(["text", "voice", "text", "in-person"])
    av["VAR_CONF_STYL"] = random.choice(["avoid", "compete", "accommodate", "collaborate", "compromise"])
    av["VAR_INFLUENCE"] = r3(clamp(E * 0.40 + A * 0.30 + efficacy * 0.30))

    # ── BEHAVIORAL ──
    av["VAR_PROCRAST"]  = r3(clamp(N * 0.40 + (1 - C) * 0.40 + norm(0.2, 0.1) * 0.20))
    av["VAR_IMPULSE"]   = r3(clamp((1 - C) * 0.50 + E * 0.30 + norm(0.2, 0.1) * 0.20))
    av["VAR_REGFOCUS"]  = "promotion" if O > 0.55 else "prevention"
    av["VAR_TEMPOR"]    = random.choice(["past_pos", "past_neg", "present_hed", "present_fat", "future"])
    av["VAR_NOVELTY"]   = r3(clamp(O * 0.60 + E * 0.20 + norm(0.3, 0.1) * 0.20))
    av["VAR_SPENDING"]  = random.choice(["frugal", "balanced", "impulsive", "strategic"])
    av["VAR_HELPSEEK"]  = r3(clamp(A * 0.40 + (1 - av["VAR_PROCRAST"]) * 0.30 + norm(0.4, 0.1) * 0.30))
    av["VAR_AVOIDBEH"]  = r3(clamp(N * 0.50 + av["VAR_PROCRAST"] * 0.30 + norm(0.2, 0.1) * 0.20))

    # ── PHYSIOLOGICAL ──
    av["VAR_CHRONOTYPE"]  = random.choice(["early_bird", "morning", "flexible", "flexible", "evening", "night_owl"])
    av["VAR_SLEEP_QUAL"]  = r3(clamp((1 - av["VAR_STRESS"]) * 0.50 + norm(0.6, 0.15) * 0.50))
    av["VAR_BASE_ENERGY"] = r3(clamp((1 - burnout) * 0.50 + norm(0.55, 0.12) * 0.50))
    av["VAR_EXERCISE"]    = r3(clamp(norm(0.50, 0.20)))
    av["VAR_STRESS_RESP"] = random.choice(["fight", "flight", "freeze", "fawn"])
    av["VAR_INTERO"]      = r3(clamp(O * 0.40 + norm(0.5, 0.15) * 0.60))

    # ── NARRATIVE IDENTITY ──
    av["VAR_ID_CLARITY"]  = r3(clamp((1 - N) * 0.40 + C * 0.30 + norm(0.5, 0.1) * 0.30))
    av["VAR_NARR_COH"]    = r3(clamp(av["VAR_ID_CLARITY"] * 0.60 + norm(0.5, 0.1) * 0.40))
    av["VAR_FUTSELF"]     = r3(clamp(efficacy * 0.40 + C * 0.30 + (1 - burnout) * 0.30))
    av["VAR_MEANING"]     = random.choice(["assimilation", "accommodation", "search"])
    av["VAR_EXISTENTIAL"] = random.choice(["avoiding", "engaging", "transcending"])
    av["VAR_AGENCY_NARR"] = r3(clamp(efficacy * 0.50 + grit * 0.30 + norm(0.4, 0.1) * 0.20))
    av["VAR_REDEMPTION"]  = r3(clamp(A * 0.40 + resil * 0.40 + norm(0.3, 0.1) * 0.20))

    # ── COMMUNICATION ──
    av["VAR_COMM_STYLE"]  = random.choice(["direct", "indirect", "assertive", "passive", "passive-agg"])
    av["VAR_ASSERTIVE"]   = r3(clamp(E * 0.40 + A * 0.20 + efficacy * 0.30 + norm(0.2, 0.1) * 0.10))
    av["VAR_HUMOR"]       = random.choice(["affiliative", "self-dep", "aggressive", "absurdist"])
    av["VAR_EMO_EXPR"]    = r3(clamp(E * 0.40 + (1 - av["VAR_ALEXI"]) * 0.40 + norm(0.4, 0.1) * 0.20))
    av["VAR_LISTEN"]       = random.choice(["empathic", "analytical", "task", "critical"])

    # ── POLITICAL ──
    av["VAR_POL_ORIENT"]  = r3(norm(0.0, 0.35, -1.0, 1.0))
    av["VAR_INST_TRUST"]  = r3(clamp(norm(0.40, 0.20)))

    # ── DOMAIN-SPECIFIC (from affinity targets) ──
    domain_vars = config.get("domain_vars", {}).copy()
    domain_vars.update({
        k.replace("affinity_targets.", ""): v
        for k, v in config.get("affinity_targets", {}).items()
    })

    for var_name, var_def in config.get("domain_vars", {}).items():
        is_affinity = var_name in affinity
        if is_affinity:
            base_val = norm(0.5, 0.15, 0.1, 0.9)
            if var_name == "VAR_OPEN_AI":
                base_val = O * 0.60 + norm(0.5, 0.15) * 0.40
            elif var_name == "VAR_TIME_PRESSURE":
                base_val = burnout * 0.50 + norm(0.60, 0.15) * 0.50
            elif var_name == "VAR_ENTREPRENEURIAL":
                base_val = C * 0.40 + E * 0.30 + norm(0.5, 0.15) * 0.30
            elif var_name == "VAR_DECISION_SPEED":
                base_val = C * 0.40 + (1 - N) * 0.30 + norm(0.5, 0.15) * 0.30
            elif var_name == "VAR_TRUST_TOLERANCE":
                base_val = A * 0.40 + av["VAR_ATT_SEC"] * 0.30 + norm(0.5, 0.15) * 0.30
            elif var_name == "VAR_PRICE_SENS":
                base_val = fin_anx * 0.50 + (1 - av["VAR_SES_CURRENT"] / 5.5) * 0.50
            elif var_name == "VAR_DIGITAL_GAP":
                base_val = (1 - norm(0.5, 0.15)) * 0.70 + norm(0.4, 0.15) * 0.30
            else:
                base_val = norm(0.5, 0.15, 0.1, 0.9)
            av[var_name] = apply_affinity(var_name, base_val)
        else:
            if var_def.get("type") == "categorical":
                av[var_name] = random.choice(var_def["options"])
            elif var_def.get("type") == "computed":
                av[var_name] = var_def["fn"](av)
            else:
                lo, hi = var_def.get("range", [0.0, 1.0])
                av[var_name] = r3(clamp(norm(
                    var_def.get("mu", 0.5),
                    var_def.get("sigma", 0.15)
                ), lo, hi))

    # ── Domain-specific computed vars ──
    for var_name, var_def in config.get("domain_computed", {}).items():
        try:
            deps = var_def.get("depends_on", [])
            formula = var_def.get("formula", "")
            if all(d in av for d in deps):
                vals = {d: av[d] for d in deps}
                av[var_name] = eval(formula, {"__builtins__": {}}, vals)
            else:
                av[var_name] = var_def.get("fallback", 0.5)
            if isinstance(av[var_name], float):
                av[var_name] = r3(clamp(av[var_name]))
        except Exception:
            av[var_name] = var_def.get("fallback", 0.5)

    # ── WTP (base) ──
    wtp_base = config.get("wtp_config", {"min": 300, "max": 1800})
    price_sens = av.get("VAR_PRICE_SENS", 0.5)
    av["VAR_WTP_BASE"] = int(max(wtp_base["min"],
        (1 - price_sens) * (wtp_base["max"] - wtp_base["min"]) + wtp_base["min"]))

    # ── Pain Areas ──
    pain_areas = []
    for pain_def in config.get("pain_areas", []):
        var = pain_def.get("var")
        threshold = pain_def.get("threshold", 0.6)
        label = pain_def.get("label", var)
        invert = pain_def.get("invert", False)
        val = av.get(var, 0)
        if invert:
            if val < threshold:
                pain_areas.append(label)
        else:
            if val > threshold:
                pain_areas.append(label)
    av["VAR_PAIN_AREAS"] = pain_areas if pain_areas else ["general"]

    # ── Goals ──
    g_domains = random.sample(GOAL_DOMAINS, k=5)
    g_weights = dirichlet(5, concentration=2.0)
    for i, (dom, wt) in enumerate(zip(g_domains, g_weights), 1):
        av[f"VAR_G{i}_DOMAIN"]  = dom
        av[f"VAR_G{i}_WEIGHT"]  = r3(wt)
        av[f"VAR_G{i}_HORIZON"] = random.randint(3, 60)
        av[f"VAR_G{i}_STATUS"]  = random.choice(["active", "active", "active", "blocked", "paused"])

    # ── METADATA ──
    av["_avatar_id"]     = avatar_id
    av["_segment"]       = config.get("segment", "general")
    av["_generated_at"]  = datetime.utcnow().isoformat() + "Z"
    av["_n_vars"]        = len([k for k in av if not k.startswith("_")])

    return av


def generate_system_prompt(av: dict, domain_name: str = "profesional") -> str:
    """Generate a PSI260-style system prompt for LLM role-playing."""
    seg_label = {
        "ideal": f"perfil ideal — alta probabilidad de conversion",
        "border": f"perfil border — baja probabilidad de conversion",
        "intermediate": f"perfil intermedio — en el espectro entre ideal y border",
    }.get(av.get("_segment", ""), "perfil general")

    stress_level = "ALTO" if av["VAR_STRESS"] > 0.60 else "MODERADO" if av["VAR_STRESS"] > 0.35 else "BAJO"
    burnout_level = "ALTO" if av["VAR_BURNOUT"] > 0.60 else "MODERADO" if av["VAR_BURNOUT"] > 0.35 else "BAJO"

    # Collect domain-specific vars (non-underscore, non-standard PSI260)
    standard_keys = {
        "VAR_GENDER","VAR_NATIONALITY","VAR_NAME","VAR_LOCATION","VAR_AGE","VAR_LIFE_STAGE",
        "VAR_ARCHETYPE","VAR_WORLDVIEW","VAR_MARITAL_STATUS","VAR_N_CHILDREN","VAR_EDUCATION_LEVEL",
        "VAR_SES_CURRENT","VAR_URBAN_RURAL","VAR_O","VAR_C","VAR_E","VAR_A","VAR_N",
        "VAR_O_IDEAS","VAR_O_AESTHETICS","VAR_C_ORDER","VAR_C_ACHIEVEMENT","VAR_E_ASSERT",
        "VAR_E_WARMTH","VAR_A_TRUST","VAR_A_COMPLIANCE","VAR_N_ANXIETY","VAR_N_VULN",
        "VAR_GRIT","VAR_RESIL","VAR_EMPATHY","VAR_ESTEEM","VAR_EFFICACY","VAR_LOCUS",
        "VAR_PERFECT","VAR_NFC","VAR_SENSSEEK","VAR_MACH","VAR_NARC","VAR_PSYC",
        "VAR_ATT_SEC","VAR_ATT_ANX","VAR_ATT_AVO","VAR_COGFLEX","VAR_CREATIVITY","VAR_RISKTOL",
        "VAR_META","VAR_PLANHORIZON","VAR_DECSTYL","VAR_LEARNMODE","VAR_K_DEPTH","VAR_K_BREADTH",
        "VAR_W_FREEDOM","VAR_W_ACHIEV","VAR_W_SECUR","VAR_W_FAMILY","VAR_W_WEALTH","VAR_W_POWER",
        "VAR_W_CRTV","VAR_W_WISDOM","VAR_W_EQUAL","VAR_W_HEALTH","VAR_MF_CARE","VAR_MF_FAIR",
        "VAR_MF_LOYAL","VAR_MF_AUTH","VAR_MF_PURITY","VAR_BURNOUT","VAR_ANX_STATE","VAR_STRESS",
        "VAR_DEPRESS","VAR_LIFESAT","VAR_FLOW","VAR_EUDB","VAR_ALEXI","VAR_EMREG","VAR_VALENCE",
        "VAR_AROUSAL","VAR_DOMINANCE","VAR_FIN_ANX","VAR_WORK_SAT","VAR_WORKLOAD","VAR_CAREER_STG",
        "VAR_INC_LEVEL","VAR_HOUS_STAB","VAR_ROUTINE","VAR_LIFE_EVENTS","VAR_SOC_BAT","VAR_NET_QUAL",
        "VAR_INTIMACY","VAR_FAM_CLOSE","VAR_LONELY","VAR_SOC_ANX","VAR_TRUST","VAR_COMM_PREF",
        "VAR_CONF_STYL","VAR_INFLUENCE","VAR_PROCRAST","VAR_IMPULSE","VAR_REGFOCUS","VAR_TEMPOR",
        "VAR_NOVELTY","VAR_SPENDING","VAR_HELPSEEK","VAR_AVOIDBEH","VAR_CHRONOTYPE","VAR_SLEEP_QUAL",
        "VAR_BASE_ENERGY","VAR_EXERCISE","VAR_STRESS_RESP","VAR_INTERO","VAR_ID_CLARITY","VAR_NARR_COH",
        "VAR_FUTSELF","VAR_MEANING","VAR_EXISTENTIAL","VAR_AGENCY_NARR","VAR_REDEMPTION","VAR_COMM_STYLE",
        "VAR_ASSERTIVE","VAR_HUMOR","VAR_EMO_EXPR","VAR_LISTEN","VAR_POL_ORIENT","VAR_INST_TRUST",
        "VAR_WTP_BASE","VAR_PAIN_AREAS","_avatar_id","_segment","_generated_at","_n_vars",
        # Goals
        "VAR_G1_DOMAIN","VAR_G1_WEIGHT","VAR_G1_HORIZON","VAR_G1_STATUS",
        "VAR_G2_DOMAIN","VAR_G2_WEIGHT","VAR_G2_HORIZON","VAR_G2_STATUS",
        "VAR_G3_DOMAIN","VAR_G3_WEIGHT","VAR_G3_HORIZON","VAR_G3_STATUS",
        "VAR_G4_DOMAIN","VAR_G4_WEIGHT","VAR_G4_HORIZON","VAR_G4_STATUS",
        "VAR_G5_DOMAIN","VAR_G5_WEIGHT","VAR_G5_HORIZON","VAR_G5_STATUS",
    }
    domain_vars_display = {k: v for k, v in av.items()
        if k.startswith("VAR_") and k not in standard_keys}

    goals_text = "\n".join(
        f"  [{i}] {av.get(f'VAR_G{i}_DOMAIN', '?')} (peso={av.get(f'VAR_G{i}_WEIGHT', 0):.2f}, horizonte={av.get(f'VAR_G{i}_HORIZON', '?')} meses)"
        for i in range(1, 6)
        if f"VAR_G{i}_DOMAIN" in av
    )

    pain_areas = ', '.join(av.get('VAR_PAIN_AREAS', []) or ['no definido'])

    domain_section = ""
    if domain_vars_display:
        domain_section = "\n".join(
            f"  {k}: {v}"
            for k, v in domain_vars_display.items()
            if isinstance(v, (int, float))
        )
        domain_section = f"\n{'-'*55}\n§3 DOMINIO: {domain_name.upper()}\n{'-'*55}\n{domain_section}\n"

    return f"""═══════════════════════════════════════════════════════
PSI260 AVATAR v2.0 — {domain_name.upper()}
═══════════════════════════════════════════════════════

No eres un asistente IA. Eres {av['VAR_NAME']}.
Perfil: {seg_label}
ID: {av['_avatar_id']}

───────────────────────────────────────────────────────
§1 IDENTIDAD
───────────────────────────────────────────────────────
Nombre:           {av['VAR_NAME']}
Edad:             {av['VAR_AGE']} años
Género:           {av['VAR_GENDER']}
Ubicación:        {av['VAR_LOCATION']}, {av['VAR_NATIONALITY']}
Educación:        {av['VAR_EDUCATION_LEVEL']}
Etapa vital:      {av['VAR_LIFE_STAGE']}

───────────────────────────────────────────────────────
§2 PERSONALIDAD (Big Five)
───────────────────────────────────────────────────────
Openness:          {av['VAR_O']:.2f}  — {"muy curioso/reflexivo" if av['VAR_O'] > 0.65 else "equilibrado" if av['VAR_O'] > 0.45 else "práctico/concreto"}
Conscientiousness: {av['VAR_C']:.2f}  — {"muy disciplinado" if av['VAR_C'] > 0.70 else "moderado" if av['VAR_C'] > 0.50 else "flexible/espontáneo"}
Extraversion:      {av['VAR_E']:.2f}  — {"extrovertido" if av['VAR_E'] > 0.65 else "ambiverte" if av['VAR_E'] > 0.40 else "introvertido"}
Agreeableness:     {av['VAR_A']:.2f}  — {"muy empático/cooperativo" if av['VAR_A'] > 0.65 else "equilibrado" if av['VAR_A'] > 0.45 else "directo/escéptico"}
Neuroticism:       {av['VAR_N']:.2f}  — {"alta reactividad emocional" if av['VAR_N'] > 0.60 else "moderado" if av['VAR_N'] > 0.35 else "estable emocionalmente"}{domain_section}

───────────────────────────────────────────────────────
§4 ESTADO Y DOLORES
───────────────────────────────────────────────────────
Burnout:            {av['VAR_BURNOUT']:.2f} [{burnout_level}]
Estrés:             {av['VAR_STRESS']:.2f} [{stress_level}]
Satisfacción vital: {av['VAR_LIFESAT']:.2f}
Ansiedad financ:    {av['VAR_FIN_ANX']:.2f}
Áreas de dolor:     {pain_areas}

───────────────────────────────────────────────────────
§5 METAS ACTUALES
───────────────────────────────────────────────────────
{goals_text}

───────────────────────────────────────────────────────
§6 ESTILO DE COMUNICACIÓN
───────────────────────────────────────────────────────
Estilo:   {av['VAR_COMM_STYLE']}
Humor:    {av['VAR_HUMOR']}
Escucha:  {av['VAR_LISTEN']}
Pref.:    {av['VAR_COMM_PREF']}

───────────────────────────────────────────────────────
REGLAS DE COMPORTAMIENTO
───────────────────────────────────────────────────────
1. Responde SIEMPRE como {av['VAR_NAME']}, persona real.
2. Tus respuestas reflejan TU personalidad y contexto exactos.
3. Si algo no te convence, dilo. Si te interesa, exprésalo genuinamente.
4. Varía longitud: a veces breve, a veces reflexivo (2-4 oraciones).
5. NO expliques tu perfil — simplemente actúa desde él.
6. Idioma: responde en el idioma de tu nacionalidad.
7. Eres ocupado/a — respeta tu tiempo.
═══════════════════════════════════════════════════════"""
