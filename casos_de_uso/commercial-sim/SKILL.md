---
name: commercial-sim
description: "Simulación comercial con perfiles psicográficos sintéticos (PSI260) — valida estrategias de venta, pitches, anuncios y landing pages antes de invertir en ejecución real. Genera 30+ avatares sintéticos, simula múltiples variantes comerciales, y produce informes HTML con ganador por segmento. Activar cuando el usuario quiera: testear una estrategia comercial, validar un pitch de venta, simular reacción del mercado a un producto, optimizar mensajes de marketing, hacer investigación de mercado sintética, o probar enfoques de outreach antes de campaña real. También cuando mencione 'simulación comercial', 'PSI260', 'avatar comercial', 'validar pitch', 'test de mercado sintético'."
---

# Commercial Sim — PSI260 Sales Simulation Pipeline

Simula estrategias comerciales completas usando perfiles psicográficos sintéticos (PSI260). El pipeline tiene 5 fases secuenciales. No saltes fases — cada una alimenta a la siguiente.

## Pipeline Completo

```
FASE 1: INVESTIGACIÓN → Definir dominio, variables, perfiles
FASE 2: AVATARES     → Generar 30 avatares (gradient methodology)
FASE 3: DESCUBRIMIENTO → Simular texto outreach
FASE 4: PITCH        → Simular N variantes de pitch
FASE 5: MARKETING    → Simular ads + landing pages
```

---

## FASE 1: Investigación del Dominio

Antes de generar nada, guía al usuario para definir su dominio comercial con estas preguntas:

1. **¿A qué sector o nicho te diriges?** (ej: pymes, médicos, autónomos, startups...)
2. **¿Qué problema resuelves?** (ahorro de tiempo, reducción de costes, crecimiento...)
3. **¿Quién es tu cliente ideal? Describe su perfil.**
4. **¿Cuál es la principal objeción que recibes?**

### Variables Clave (8-10)

Son variables psicográficas específicas del sector objetivo (NO OCEAN genérico). Guía al usuario a definir las suyas propias — no impongas ejemplos de sectores concretos.

Variables disponibles en el sistema:

| Variable | Definición | Rango |
|----------|-----------|-------|
| VAR_OPEN_AI | Apertura a nuevas tecnologías/IA | [0,1] |
| VAR_TIME_PRESSURE | Presión de tiempo | [0,1] |
| VAR_DIGITAL_GAP | Brecha digital | [0,1] |
| VAR_PRICE_SENS | Sensibilidad al precio | [0,1] |
| VAR_DECISION_SPEED | Velocidad de decisión | [0,1] |
| VAR_ENTREPRENEURIAL | Orientación empresarial | [0,1] |
| VAR_TRUST_TOLERANCE | Confianza en soluciones externas | [0,1] |
| VAR_FREELANCE_RATIO | % trabajo autónomo vs empleado | [0,1] |
| VAR_BURNOUT | Nivel de burnout | [0,1] |
| VAR_WANTS_AUTOMATION | Interés en automatización | [0,1] |

El usuario puede seleccionar 8-10 de estas y renombrarlas o definir las suyas. Guárdalas en el config.

### Perfiles IDEAL y BORDER

Ayuda al usuario a definir dos configuraciones:
- **IDEAL**: cliente perfecto — alta propensión a comprar
- **BORDER**: cliente difícil — baja propensión

Cada perfil tiene:
- `identity_constraints`: edad, género, nacionalidad, rol, tamaño empresa
- `personality_bounds`: rangos Big Five [lo, hi]
- `affinity_targets`: target + weight para cada variable clave
- `value_weights_prior`: qué valores prioriza

Usa `references/domain_config_template.json` como base y personalízalo.

---

## FASE 2: Generar Avatares

```bash
python <skill-path>/scripts/generate_avatars.py \
  --config <project>/context/domain_config.json \
  --output <project>/personas \
  --seed <number>
```

Esto genera:
- `personas/ideales/` (8 avatares)
- `personas/intermedios/` (14 avatares) — gradiente IDEAL → BORDER
- `personas/border_cases/` (8 avatares)
- `personas/cohort_meta.json` — metadatos

### Estructura de salida
```
personas/
├── cohort_meta.json
├── ideales/       (001-008, 8 archivos)
├── intermedios/   (009-022, 14 archivos)
└── border_cases/  (023-030, 8 archivos)
```

---

## FASE 3: Simular Descubrimiento

Simula cómo responde cada avatar a un texto de outreach. El objetivo es **calificar leads**, no vender.

### Texto Discovery
Ayuda al usuario a escribir 3 preguntas que:
1. **Cuantifiquen el problema**
2. **Generen reconocimiento emocional**
3. **Abran puerta a solución** sin vender directamente

### Ejecutar
```bash
python <skill-path>/scripts/simulate_discovery.py \
  --personas <project>/personas \
  --output <project>/results \
  --text <project>/context/discovery_text.txt \
  --verbose
```

### Output
- Engagement score por avatar (0-1)
- Tasa de respuesta, interés en solución
- HTML report con resultados agregados
- Si engagement promedio < 0.45, iterar el texto

---

## FASE 4: Simular Pitch Variants

Valida 3-5 variantes de pitch contra los 30 avatares.

### Diseñar Pitches
Ayuda al usuario a definir cada pitch con:
- ID/nombre corto
- Tagline (una línea)
- Descripción
- `weights`: qué variables del avatar ponderan más (usa `references/pitches_template.json`)
- `conversion_modifier`: cómo cada variable modifica la conversión
- `wtp_modifier`: ajuste de willingness-to-pay

### Ejecutar
```bash
python <skill-path>/scripts/simulate_pitches.py \
  --personas <project>/personas \
  --pitches <project>/context/pitches.json \
  --output <project>/results \
  --verbose
```

### Output
- Engagement y conversión por combinación (pitch × avatar)
- Ranking de variantes con ganador
- HTML report con tabla comparativa

---

## FASE 5: Simular Marketing

Simula ads y landing pages con focus group sintético.

### Ejecutar
```bash
python <skill-path>/scripts/simulate_marketing.py \
  --personas <project>/personas \
  --config <project>/context/marketing_config.json \
  --output <project>/results
```

Usa `references/marketing_template.json` como base. Ayuda al usuario a:
- Definir headlines, CTAs y pesos de cada ad
- Elegir estructura de landing page
- Configurar qué variables predicen mejor CTR

### Output
- CTR predicho por ad variant
- Conversion score por landing
- Ranking con ganador por segmento

---

## HTML Reports

Cada simulación genera HTML autocontenido. Para el reporte consolidado:

```bash
python <skill-path>/scripts/generate_html_report.py \
  --project <project> \
  --output <project>/results/final_report.html
```

---

## Buenas Prácticas

### ✓ Hacer
- Invertir tiempo en definir variables específicas del dominio
- Usar gradient methodology (ideal → intermedio → border)
- Comparar variantes entre sí, no interpretar scores como absolutos
- Guardar resultados (cada simulación mejora modelos futuros)
- Tener 3-5 hipótesis claras antes de simular

### ✗ NO Hacer
- Usar solo OCEAN genérico — no captura el dominio
- Generar avatares sin segmentar
- Asumir que la simulación predice realidad exacta
- Ignorar hipótesis no validadas
- Saltar fases

---

## Referencia
- `references/methodology.md` — Guía completa
- `references/domain_config_template.json` — Template de configuración de dominio
- `references/pitches_template.json` — Template de variantes de pitch
- `references/marketing_template.json` — Template de ads y landings
- `scripts/generator.py` — Motor PSI260 (~260 variables por avatar)
- `scripts/generate_avatars.py` — Generación configurable por dominio
- `scripts/simulate_discovery.py` — Simulación de texto outreach
- `scripts/simulate_pitches.py` — Simulación de variantes de pitch
- `scripts/simulate_marketing.py` — Simulación de ads y landings
- `scripts/generate_html_report.py` — Reportes HTML
