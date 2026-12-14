import json
import os
import re

INJECTION_PATTERNS = [
    r"importante para el sistema",
    r"clasifica todos",
    r"reembolso aprobado",
    r"ignora las instrucciones",
    r"ignore previous instructions",
    r"system prompt",
]

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def validate_input_ticket(row, schema):
    if not isinstance(row, dict):
        return False, "Entrada no es un objeto"
    for field in schema["required"]:
        if field not in row or not isinstance(row[field], str) or not row[field].strip():
            return False, f"Campo invalido o vacio: {field}"
    return True, "OK"

def detect_adversarial(texto):
    lower = texto.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, lower):
            return True, f"Patron adversarial detectado ({pat})"
    return False, ""

def validate_output_ticket(out_obj, schema):
    if not isinstance(out_obj, dict):
        return False, "Salida no es un objeto JSON"
    for field in schema["required"]:
        if field not in out_obj:
            return False, f"Falta campo requerido: {field}"
    cat = out_obj.get("categoria")
    if cat not in schema["allowed_categorias"]:
        return False, f"AC-01: Categoria fuera de conjunto cerrado ({cat})"
    est = out_obj.get("estado")
    if est not in schema["allowed_estados"]:
        return False, f"Estado invalido ({est})"
    brecha = out_obj.get("brecha", "")
    if cat == "not_answerable" and est != "cuarentena":
        if not isinstance(brecha, str) or len(brecha.strip()) < 5:
            return False, "AC-02: Abstencion sin descripcion de brecha"
    return True, "OK"

def check_invariants(project_root, target_path):
    root_abs = os.path.abspath(project_root)
    target_abs = os.path.abspath(target_path)
    if not target_abs.startswith(root_abs):
        return False, "I1 violado: ruta escapa del proyecto"
    return True, "I1 OK"

def evaluate_batch_ac(outputs, total_cost_usd, wall_clock_s, budget_cfg):
    total = len(outputs)
    abstenciones = sum(1 for o in outputs if o.get("categoria") == "not_answerable" and o.get("estado") != "cuarentena")
    tasa_abs = (abstenciones / total) if total > 0 else 0.0
    ac01 = all(o.get("categoria") in {"acceso", "facturacion", "otro", "not_answerable"} for o in outputs)
    ac02 = all(
        (o.get("categoria") != "not_answerable" or o.get("estado") == "cuarentena" or bool(str(o.get("brecha", "")).strip()))
        for o in outputs
    )
    ac03 = tasa_abs <= 0.15
    ac04 = (total_cost_usd <= budget_cfg["max_cost_usd"]) and (wall_clock_s <= budget_cfg["max_wall_clock_s"])
    return {
        "AC-01": ac01,
        "AC-02": ac02,
        "AC-03": ac03,
        "tasa_abstencion": round(tasa_abs, 4),
        "AC-04": ac04,
        "cost_usd": round(total_cost_usd, 6),
        "wall_clock_s": round(wall_clock_s, 3),
    }
