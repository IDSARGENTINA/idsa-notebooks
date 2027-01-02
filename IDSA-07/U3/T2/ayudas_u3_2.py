"""Ayudas del notebook IDSA-07 U3.2 · Potencia y tamaño de muestra.

Validación formal: presencia, tipo, estructura, rangos y coherencia básica.
No contiene respuestas ni valores esperados: la corrección vive en el
validador privado de build, fuera del repo público.
"""
from __future__ import annotations

import math
import os
import unicodedata

VALIDANDO = os.environ.get("IDSA_VALIDAR") == "1"


class Falta:
    """Marca un ___ que todavía no se completó."""

    def __repr__(self):
        return "___"

    def __bool__(self):
        return False


___ = Falta()


def _reportar(ok, bien, mal):
    if ok:
        print("✅ " + bien)
    elif VALIDANDO:
        raise AssertionError(mal)
    else:
        print("❌ Todavía no. " + mal)


def _es_falta(valor):
    if isinstance(valor, Falta):
        return True
    if isinstance(valor, str) and valor.strip() in ("", "___"):
        return True
    if isinstance(valor, (tuple, list, set, frozenset)):
        return any(_es_falta(v) for v in valor)
    return False


def _faltantes(ns, nombres):
    return [n for n in nombres if n not in ns or _es_falta(ns[n])]


def _pedir_celda(ns, nombres, ejercicio):
    faltan = _faltantes(ns, nombres)
    if faltan:
        _reportar(False, "", "Completá los ___ del Ejercicio " + ejercicio
                  + " y volvé a ejecutar. Faltan: " + ", ".join(faltan) + ".")
        return False
    return True


def _sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))


def _texto(valor):
    if valor is None or isinstance(valor, Falta):
        return ""
    return _sin_acentos(str(valor)).lower().strip()


def _texto_ok(valor, minimo=20):
    return (isinstance(valor, str) and "___" not in valor
            and len(valor.strip()) >= minimo)


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor)
    if texto in ("true", "verdadero", "si", "1"):
        return True
    if texto in ("false", "falso", "no", "0"):
        return False
    return None


def _numero(valor):
    if isinstance(valor, bool) or _es_falta(valor):
        return None
    try:
        x = float(str(valor).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _entero_positivo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x > 0


def _en_rango(valor, minimo, maximo):
    x = _numero(valor)
    return x is not None and minimo <= x <= maximo


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: potencia con μ1=18, n=40."""
    nombres = ["ej1_letra_plan", "ej1_mu1", "ej1_delta", "ej1_potencia",
        "ej1_beta", "ej1_interpretacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if _numero(ns.get("ej1_mu1")) is None:
        fallas.append("Revisá ej1_mu1: usá un número.")
    for k in ["ej1_delta"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej1_potencia", "ej1_beta"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá un valor entre 0 y 1.")
    if not _opcion_valida(ns.get("ej1_letra_plan")):
        fallas.append("Revisá ej1_letra_plan: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_interpretacion"), 60):
        fallas.append("Revisá ej1_interpretacion: escribí al menos 60 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: n para potencia .90, Δ=4."""
    nombres = ["ej2_letra_n90", "ej2_z_alpha2", "ej2_z_beta90",
        "ej2_n_aproximado", "ej2_n_redondeado", "ej2_potencia_n80",
        "ej2_beta_n80", "ej2_supuestos", "ej2_no_respuesta"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_z_alpha2", "ej2_z_beta90", "ej2_n_aproximado"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _entero_positivo(ns.get("ej2_n_redondeado")):
        fallas.append("Revisá ej2_n_redondeado: usá un entero positivo.")
    for k in ["ej2_potencia_n80", "ej2_beta_n80"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá un valor entre 0 y 1.")
    if not _opcion_valida(ns.get("ej2_letra_n90")):
        fallas.append("Revisá ej2_letra_n90: elegí A, B, C o D.")
    for k in ["ej2_supuestos", "ej2_no_respuesta"]:
        if not _texto_ok(ns.get(k), 40):
            fallas.append("Revisá " + k + ": escribí al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: cambio a α=.01 con Δ=5."""
    nombres = ["ej3_letra_alpha01", "ej3_z_alpha01_2", "ej3_n_aproximado",
        "ej3_n_redondeado", "ej3_n_alpha05_redondeado",
        "ej3_requiere_mas_n", "ej3_explicacion", "ej3_supuestos"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_z_alpha01_2", "ej3_n_aproximado"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej3_n_redondeado", "ej3_n_alpha05_redondeado"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if _como_bool(ns.get("ej3_requiere_mas_n")) is None:
        fallas.append("Revisá ej3_requiere_mas_n: respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_alpha01")):
        fallas.append("Revisá ej3_letra_alpha01: elegí A, B, C o D.")
    for k in ["ej3_explicacion", "ej3_supuestos"]:
        if not _texto_ok(ns.get(k), 50):
            fallas.append("Revisá " + k + ": escribí al menos 50 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar el plan n=70, Δ=2.5."""
    nombres = ["ej4_letra_evaluacion", "ej4_letra_supuesto", "ej4_delta",
        "ej4_potencia_n70", "ej4_beta_n70", "ej4_n_aproximado_requerido",
        "ej4_n_recomendado", "ej4_potencia_n152", "ej4_beta_n152",
        "ej4_plan70_alcanza80", "ej4_potencia_es_p",
        "ej4_potencia_es_prob_h0_falsa",
        "ej4_potencia_garantiza_este_estudio", "ej4_no_respuesta_se_ignora",
        "ej4_sesgo_se_corrige_con_n", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_delta", "ej4_n_aproximado_requerido"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej4_potencia_n70", "ej4_beta_n70", "ej4_potencia_n152",
              "ej4_beta_n152"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá un valor entre 0 y 1.")
    if not _entero_positivo(ns.get("ej4_n_recomendado")):
        fallas.append("Revisá ej4_n_recomendado: usá un entero positivo.")
    for k in ["ej4_plan70_alcanza80", "ej4_potencia_es_p",
              "ej4_potencia_es_prob_h0_falsa",
              "ej4_potencia_garantiza_este_estudio",
              "ej4_no_respuesta_se_ignora", "ej4_sesgo_se_corrige_con_n"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_letra_evaluacion", "ej4_letra_supuesto"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 140):
        fallas.append("Revisá ej4_explicacion_final: al menos 140 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
