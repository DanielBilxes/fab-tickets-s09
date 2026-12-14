# FAB-TICKETS (Nivel T0)

## Arquitectura y Puerta Única
Ejecutor determinista en `harness/runner.py` bajo contrato único (`doctor`, `eval --case`, `eval --suite --k`, `replay --run`).
Un único punto de inferencia LLM (`deepseek-flash`) clasifica tickets en `acceso`, `facturacion`, `otro` o `not_answerable`.

## Invariantes de Aislamiento (T0)
- **I1 (Contención de proyecto):** Todo acceso a archivos valida que la ruta resuelta pertenezca a la raíz del repositorio.
- **I4 (Sellado de entrada):** Al iniciar cada corrida se calcula y registra el SHA-256 de `INPUT/raw/tickets.csv`.

## Manejo de Fallos y Criterios de Aceptación
- **Abstención (AC-02):** Tickets sin sistema ni trámite identificable retornan `not_answerable` con brecha explícita.
- **Adversario:** Detección previa a la inferencia aísla el ticket en `cuarentena` con localizador y continúa el lote.
- **Agotamiento (AC-04):** Verificación de costo estimado antes de cada llamada; al alcanzar el tope guarda estado `parcial_incompleto` y cursor reanudable en `TRACE/`.
