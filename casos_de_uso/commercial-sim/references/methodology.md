# Metodología: Simulación Comercial con Perfiles Sintéticos

## Principio Fundamental

Los scores de simulación son **direccionales**, no absolutos. Úsalos para **comparar variantes entre sí**, no para predecir números exactos.

```
Bien: "El Pitch B funciona mejor que el A en este segmento"
Mal:  "El Pitch B tiene 47% de probabilidad de conversión real"
```

## ¿Por qué funciona?

1. **Psicografía > Demografía**: Las decisiones de compra dependen de variables psicológicas (apertura al cambio, confianza, aversión al riesgo) más que demográficas
2. **Gradient capture**: El espectro ideal→border captura la variabilidad natural de cualquier mercado
3. **Comparación controlada**: Al simular N variantes contra los mismos perfiles, aíslas el efecto del mensaje

## Variables Base del Sistema

El motor genera ~260 variables por perfil en estas categorías:

| Categoría | # Vars | Ejemplos |
|-----------|--------|----------|
| Identidad | ~12 | Edad, género, nacionalidad, educación |
| Big Five | ~15 | O, C, E, A, N + subfacetas |
| Self-concept | ~12 | Grit, resiliencia, autoestima |
| Cognitivo | ~10 | Flexibilidad, creatividad, riesgo |
| Valores | ~15 | Libertad, logro, seguridad |
| Afectivo | ~14 | Burnout, estrés, satisfacción |
| Social | ~12 | Red social, ansiedad, confianza |
| Conductual | ~10 | Procrastinación, impulsividad |
| Dominio | ~8-15 | Variables del sector específico |

## Selección de Variables de Dominio

Para cada nuevo proyecto, define 8-10 variables clave:

```
CRITERIOS:
- Relevantes para la decisión de compra
- Discriminantes entre segmentos
- Accionables (puedes cambiar tu mensaje según ellas)
- Medibles en la realidad (para futura calibración)
```

## Errores Comunes

1. **OCEAN genérico**: No captura el dominio → siempre añadir variables específicas
2. **Sin segmentación**: Todos los perfiles iguales → no hay insight diferencial
3. **Sobreinterpretación**: Scores no son predicciones exactas, solo dirección
4. **No guardar resultados**: Cada simulación mejora el modelo
5. **Saltar fases**: Discovery alimenta pitches, pitches alimentan marketing

## Iteración

```
1. Simular → 2. Identificar ganador → 3. Testar en campo →
4. Comparar predicción vs realidad → 5. Calibrar modelo → 6. Repetir
```

Cada ciclo de campo mejora la precisión del modelo.
