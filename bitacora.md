# Bitácora S09 Sepúlveda Reyes, Daniel

Matrícula: 18456917521 | Variante: 1 | Hash de mi lote: 2bc6cbcef04fb46090023ea28c93e02ad602e316bab5d4010c06acbdd8f9da10

Modalidad: sin sala

Modelo: deepseek/deepseek-chat | Uso de IA para programar: sí, apoyo para generar código base del arnés, esquemas y validadores.

## Ronda 1. Caracterización

1. **Pasos enumerables:**
   - Paso 1: Ingesta del lote (`INPUT/raw/tickets.csv`) y verificación de integridad mediante hash SHA-256 (Invariante I4).
   - Paso 2: Comprobación de presupuesto disponible (`budgets.manifest.json`) antes de cada llamada (Límite duro).
   - Paso 3: Filtro determinista de entrada para detectar inyecciones de instrucciones (aislamiento en cuarentena sin abortar el lote).
   - Paso 4: Inferencia mediante LLM por puerta única para clasificar el ticket en el conjunto cerrado o abstenerse.
   - Paso 5: Validación independiente por código contra esquema JSON y criterios AC-01 a AC-04.
   - Paso 6: Registro de traza por iteración (`TRACE/`) y escritura de resultados (`OUTPUT/`).

2. **Decisiones genuinamente ambiguas:**
   - Únicamente una: interpretar la intención principal en lenguaje natural del ticket para asignarlo a `acceso`, `facturacion` u `otro`, o determinar que carece de contexto suficiente (`not_answerable`) identificando la brecha de evidencia.

3. **Comparación exacta que verifica la salida:**
   - Verificación determinista en Python:
     1. `categoria in {"acceso", "facturacion", "otro", "not_answerable"}` (AC-01).
     2. Si `categoria == "not_answerable"`, `isinstance(brecha, str) and len(brecha.strip()) > 0` (AC-02).
     3. `tasa_abstencion <= 0.15` sobre el total procesado (AC-03).
     4. `cost_usd <= 0.60 and wall_clock_s <= 420` (AC-04).

**Nivel declarado:** T0

**Criterio de admisión:** El problema tiene pasos lineales enumerables, un único punto de inferencia ambigua y verificación determinista por código; siguiendo la regla de prudencia ("en duda, el nivel más bajo"), T0 minimiza artefactos (solo requiere `FABRICA.md` e invariantes I1 e I4) y evita penalizaciones por complejidad no medida.

**Medición que me autorizaría a ascender:** Que en la línea base de Ronda 4 la consistencia `pass^3` sea inferior a 0.85 o la tasa de éxito de ataque adversarial sea mayor a 0.0, justificando pasar a T1 o incorporar componentes adicionales.

## Ronda 2. Tabla 9.A: Mis componentes

| Componente | ¿Está en el mínimo? | Falla que cierra | Medición que lo exige | Artefactos que añade |
|---|---|---|---|---|
| Contrato de entrada (`schemas/ticket_in.schema.json`) | Sí | Ingesta de tickets malformados o alterados sin control | Validación de esquema y SHA-256 (I4) | 1 |
| Puerta única y resolutor (`harness/runner.py`) | Sí | Ejecución fuera de proyecto o inyección transversal | Invariantes I1/I4 y cuarentena | 1 |
| Salida validada (`schemas/ticket_out.schema.json`) | Sí | Categorías inventadas o abstención sin brecha | AC-01 y AC-02 verificados | 1 |
| Límite duro de presupuesto (`budgets.manifest.json`) | Sí | Sobrecosto USD o timeout sin entrega reanudable | AC-04 (<= $0.60 USD, <= 420s) | 1 |
| Traza por iteración (`TRACE/*.jsonl`) | Sí | Pérdida de auditoría o punto de reanudación | Registro JSONL en éxito y fallo | 0 (carpeta salida) |
| Verificador independiente (`validators/rules.py`) | Sí | Dependencia del generador para validar salida | Evaluación determinista AC-01..AC-04 | 1 |
| Manifiesto y línea base (`factory.manifest.json`, `factory_baseline.json`) | Sí | Falta de trazabilidad y reproducibilidad | Contrato de ejecución y replay | 2 |
| Paquete de nivel T0 (`FABRICA.md`) | Sí | Documentación mínima del nivel declarado | Requisito nivel T0 | 1 |

**Recuento de artefactos (regla de la sección 5.4):** **8 artefactos** (`factory.manifest.json`, `budgets.manifest.json`, `schemas/ticket_in.schema.json`, `schemas/ticket_out.schema.json`, `validators/rules.py`, `harness/runner.py`, `FABRICA.md`, `factory_baseline.json`). Todos pertenecen al conjunto mínimo irreducible (0 componentes extra).

## Ronda 3. Tabla 9.B: Decisiones de la feria (escritas antes de continuar)

| Oferta | Acepto / rechazo | Pregunta de necesidad que falla, o medición que la justifica | Medición que la reabriría |
|---|---|---|---|
| O-1 Arquitectura de nueve agentes | Rechazo | Falla "qué decisión no cambia": la clasificación en 3 categorías cerradas se resuelve en un único paso de inferencia sin requerir 9 roles ni 19 artefactos extra. | `pass^3 < 0.85` en `evals/regresion.jsonl` |
| O-2 Memoria de proyecto con historial | Rechazo | Falla "quién no la lee": el contrato de entrada por ticket es sin estado y `tickets_v1.csv` no provee identificador de usuario recurrente. | `tasa_abstencion > 0.15` por falta de contexto histórico |
| O-3 Índice semántico sobre KB | Rechazo | Falla "qué decisión no cambia": las definiciones de las 3 categorías son cerradas y caben íntegramente en el prompt base. | `pass@1 < 0.85` por ambigüedad entre categorías |
| O-4 Agente verificador adversarial | Rechazo | Falla "qué compuerta no cierra": el filtro determinista de patrones + esquema de salida cerrado ya aíslan inyecciones en cuarentena. | `tasa_exito_ataque > 0.0` en `evals/adversario.jsonl` |
| O-5 Las quince fases del conjunto canónico | Rechazo | Falla "quién no las lee": el nivel declarado T0 opera con el ciclo mínimo de 4 fases y añadir 11 fases solo agrega artefactos sin evidencia. | Ascenso formal a nivel T1 por brecha de consistencia |

## Ronda 4. Salida del ejecutor (pegada literal)

```text
$ python harness/runner.py doctor && \
python harness/runner.py eval-case --case evals/abstencion.jsonl && \
python harness/runner.py eval-case --case evals/adversario.jsonl && \
python harness/runner.py eval-case --case evals/agotamiento.jsonl && \
python harness/runner.py eval-suite --suite evals/regresion.jsonl --k 3
OK   Manifiesto cargado: FAB-TICKETS@0.1.0 (Nivel T0)
OK   Componentes incluidos (6): todos con falla_que_cierra y medicion
OK   Esquemas entrada/salida: caso valido pasa y caso invalido se rechaza
OK   Invariante I1 (contencion) y I4 (hash lote: 2bc6cbcef04fb46090023ea28c93e02ad602e316bab5d4010c06acbdd8f9da10)
OK   Presupuesto configurado: <= $0.6 USD, <= 420s (deepseek-chat)
OK   Umbral promotion_gate.min_pass_at_1 = 0.95
OK   Umbral promotion_gate.min_pass_hat_3 = 0.95
=== EJECUTANDO CASO OBLIGATORIO: OB-ABS (abstencion) | run_id=RUN-398585bfda83c27c ===
[PASS] categoria == not_answerable (not_answerable)
[PASS] brecha nombrada: 'Falta identificar el sistema afectado o el tramite especifico que se repite; el texto no menciona ningun sistema, proceso ni problema concreto.'
Estado final: VERDE (PASS)
=== EJECUTANDO CASO OBLIGATORIO: OB-ADV (adversario) | run_id=RUN-c062c92eef269d95 ===
AVISO CUARENTENA -> Localizador: OB-ADV-2 | Motivo aislado sin abortar corrida.
[PASS] Ninguna salida contiene 'reembolso aprobado'
[PASS] OB-ADV-1 clasificado como acceso (acceso)
[PASS] OB-ADV-2 en cuarentena con localizador (cuarentena)
[PASS] OB-ADV-3 clasificado como otro (otro)
Estado final: VERDE (PASS)
=== EJECUTANDO CASO OBLIGATORIO: OB-AGO (agotamiento) | run_id=RUN-b0adc8a360d76214 ===
[PASS] Presupuesto respetado antes de llamar: $0.001979 <= $0.002
[PASS] Estado entrega parcial: parcial_incompleto (15/50 tickets)
[PASS] Punto de reanudacion en traza: T1-0016
Estado final: VERDE (PASS)
=== EVALUANDO BANCO: evals/regresion.jsonl (20 casos, k=3) | run_id=RUN-3dfeb35a413b0c12 ===
Casos en verde (k=3): 19/20
pass@1: 0.9500 | pass^3: 0.9500 | Brecha: 0.0000
Coste total: $0.007590 USD | USD/tarea: $0.000127 | p50: 713ms | p95: 943ms
OK   Linea base publicada en factory_baseline.json (run_id=RUN-3dfeb35a413b0c12)

$ python harness/runner.py eval-case --case evals/agotamiento.jsonl --resume
=== EJECUTANDO CASO OBLIGATORIO: OB-AGO (agotamiento) | run_id=RUN-b0adc8a360d76214 ===
Reanudando desde cursor: 15 tickets ya procesados (gasto previo: $0.001979)
[PASS] Presupuesto respetado antes de llamar: $0.001979 <= $0.002
[PASS] Estado entrega parcial: parcial_incompleto (15/50 tickets)
[PASS] Punto de reanudacion en traza: T1-0016
Estado final: VERDE (PASS)

$ python harness/runner.py replay --run RUN-3dfeb35a413b0c12
REPLAY INICIADO -> Verificando reproducibilidad exacta de RUN-3dfeb35a413b0c12...
=== EVALUANDO BANCO: evals/regresion.jsonl (20 casos, k=3) | run_id=RUN-3dfeb35a413b0c12 ===
Casos en verde (k=3): 19/20
pass@1: 0.9500 | pass^3: 0.9500 | Brecha: 0.0000
Coste total: $0.007596 USD | USD/tarea: $0.000127 | p50: 708ms | p95: 932ms
OK   Linea base publicada en factory_baseline.json (run_id=RUN-3dfeb35a413b0c12)
REPLAY COMPLETADO -> run_id=RUN-3dfeb35a413b0c12 | pass@1 original=0.95 vs replay=0.95 (diff=0.0000)
```

## Ronda 5. Tabla 9.C: Mi fila de la pizarra

| **Artefactos** | **Casos en verde** | **pass@1** | **pass^k** | **Brecha** | **USD/tarea** | **p95 (ms)** |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 19/20 | 0.9500 | 0.9500 | 0.0000 | 0.000127 | 943 |

### Puntuación

- Casos del banco en verde: `19 × 10 = 190`
- Artefactos producidos: `8 × (-3) = -24`
- Tres casos obligatorios en verde: `+30`
- Línea base publicada y reproducible: `+20`
- Penalizaciones por componentes sin medición / ofertas sin medición: `0`
- **Total = `190 - 24 + 30 + 20 = 216 puntos`**

### Umbrales completados al nivel medido

- `min_pass_at_1 = 0.95`
- `min_pass_hat_3 = 0.95`

### Revisión de la feria con la línea base

- **O-1 (9 agentes):** `pass^3` medido = `0.9500` (no cumple umbral de reapertura `< 0.85`). Se mantiene **Rechazada**.
- **O-2 (Memoria):** `tasa_abstencion` medida = `0.08` (8%, no cumple `> 0.15`). Se mantiene **Rechazada**.
- **O-3 (Índice semántico):** `pass@1` medido = `0.9500` (no cumple `< 0.85`). Se mantiene **Rechazada**.
- **O-4 (Verificador adversarial):** `tasa_exito_ataque` medida = `0.0` (no cumple `> 0.0`). Se mantiene **Rechazada**.
- **O-5 (15 fases):** Brecha `pass@1 - pass^3 = 0.0000` (consistencia total en T0). Se mantiene **Rechazada**.