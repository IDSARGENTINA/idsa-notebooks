"""Ayudas del notebook IDSA-07 U5.3 · Reproducibilidad.

Validación formal: presencia, tipo, estructura, longitudes, rangos, opción
A–D y coherencia básica. No contiene respuestas ni constantes esperadas.
La corrección de respuestas vive en el validador privado de build.
"""
from __future__ import annotations

import math
import os
import re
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


def _texto_ok(valor, minimo=30, maximo=6000):
    return (isinstance(valor, str) and "___" not in valor
            and minimo <= len(valor.strip()) <= maximo)


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    t = _texto(valor)
    if t in ("true", "verdadero", "si", "1"):
        return True
    if t in ("false", "falso", "no", "0"):
        return False
    return None


def _numero(valor):
    if isinstance(valor, bool) or _es_falta(valor):
        return None
    try:
        x = float(str(valor).strip().replace(",", ".").replace("−", "-"))
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _entero_positivo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x > 0


def _entero_no_negativo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x >= 0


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


def con_coma(valor, decimales=2):
    s = f"{valor:,.{decimales}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _prob(valor):
    x = _numero(valor)
    return x is not None and 0 <= x <= 1


def _hex64(valor):
    if not isinstance(valor, str):
        return False
    return bool(re.fullmatch(r"[0-9a-f]{64}", valor.strip().lower()))


def _version_ok(valor):
    t = _texto(valor).replace("version", "").replace("v", "")
    return t.strip(" .") in ("1.0", "1", "1.0.0")


def _versiones_ok(valor):
    return isinstance(valor, str) and bool(valor.strip())


def verificar_ej1(ns):
    """Ejercicio 1: datos, diccionario y huella."""
    nombres = ["ej1_n_total", "ej1_n_control", "ej1_n_tratamiento",
               "ej1_ids_unicos", "ej1_faltantes", "ej1_campos",
               "ej1_version", "ej1_sha256", "ej1_unidad",
               "ej1_def_satisfecho", "ej1_def_grupo",
               "ej1_letra_diccionario", "ej1_letra_hash",
               "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_n_total", "ej1_n_control", "ej1_n_tratamiento",
              "ej1_ids_unicos", "ej1_campos"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if not _entero_no_negativo(ns.get("ej1_faltantes")):
        fallas.append("Revisá ej1_faltantes: usá un entero no negativo.")
    if not _version_ok(ns.get("ej1_version")):
        fallas.append("Revisá ej1_version: usá la versión del manifiesto.")
    if not _hex64(ns.get("ej1_sha256")):
        fallas.append("Revisá ej1_sha256: es un SHA-256 de 64 caracteres.")
    if not isinstance(ns.get("ej1_unidad"), str) or \
            not ns["ej1_unidad"].strip():
        fallas.append("Revisá ej1_unidad: escribí la unidad de observación.")
    for k, minimo in [("ej1_def_satisfecho", 15), ("ej1_def_grupo", 20),
                      ("ej1_justificacion", 40)]:
        if not _texto_ok(ns.get(k), minimo):
            fallas.append("Revisá " + k + ": escribí al menos "
                          + str(minimo) + " caracteres.")
    for k in ["ej1_letra_diccionario", "ej1_letra_hash"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: ejecución, cifras de control y entorno."""
    nombres = ["ej2_n_total", "ej2_n_control", "ej2_n_tratamiento",
               "ej2_diferencia_espera", "ej2_ee_espera", "ej2_t_welch",
               "ej2_gl_welch", "ej2_p_primario", "ej2_ic_espera_inf",
               "ej2_ic_espera_sup", "ej2_diferencia_sat_pp",
               "ej2_p_secundario", "ej2_ic_sat_inf_pp",
               "ej2_ic_sat_sup_pp", "ej2_or", "ej2_potencia",
               "ej2_semilla", "ej2_python", "ej2_numpy", "ej2_pandas",
               "ej2_scipy", "ej2_hash_ok", "ej2_letra_entorno",
               "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    numericos = ["ej2_diferencia_espera", "ej2_ee_espera",
                 "ej2_t_welch", "ej2_gl_welch", "ej2_p_primario",
                 "ej2_ic_espera_inf", "ej2_ic_espera_sup",
                 "ej2_diferencia_sat_pp", "ej2_p_secundario",
                 "ej2_ic_sat_inf_pp", "ej2_ic_sat_sup_pp", "ej2_or",
                 "ej2_potencia"]
    for k in numericos:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej2_ee_espera", "ej2_gl_welch", "ej2_or"]:
        x = _numero(ns.get(k))
        if x is not None and x <= 0:
            fallas.append("Revisá " + k + ": debe ser positivo.")
    for k in ["ej2_p_primario", "ej2_p_secundario", "ej2_potencia"]:
        if not _prob(ns.get(k)):
            fallas.append("Revisá " + k + ": es una probabilidad.")
    for a, b in [("ej2_ic_espera_inf", "ej2_ic_espera_sup"),
                 ("ej2_ic_sat_inf_pp", "ej2_ic_sat_sup_pp")]:
        xa, xb = _numero(ns.get(a)), _numero(ns.get(b))
        if xa is not None and xb is not None and not xa < xb:
            fallas.append("Revisá el IC: el extremo inferior debe ser "
                          "menor que el superior.")
    for k in ["ej2_n_total", "ej2_n_control", "ej2_n_tratamiento",
              "ej2_semilla"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej2_python", "ej2_numpy", "ej2_pandas", "ej2_scipy"]:
        if not _versiones_ok(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí la versión declarada.")
    if _como_bool(ns.get("ej2_hash_ok")) is None:
        fallas.append("Revisá ej2_hash_ok: respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_entorno")):
        fallas.append("Revisá ej2_letra_entorno: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 100):
        fallas.append("Revisá ej2_justificacion: escribí al menos "
                      "100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: plan, desviaciones y trazabilidad."""
    nombres = ["ej3_alpha", "ej3_umbral_espera_min",
               "ej3_umbral_satisfaccion_pp", "ej3_itt",
               "ej3_plan_previo", "ej3_primario_cambio",
               "ej3_desviacion_afecta_cifras", "ej3_letra_plan",
               "ej3_desviacion", "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    x = _numero(ns.get("ej3_alpha"))
    if x is None or not (0 < x < 1):
        fallas.append("Revisá ej3_alpha: está entre 0 y 1.")
    for k in ["ej3_umbral_espera_min", "ej3_umbral_satisfaccion_pp"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej3_itt", "ej3_plan_previo", "ej3_primario_cambio",
              "ej3_desviacion_afecta_cifras"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_plan")):
        fallas.append("Revisá ej3_letra_plan: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_desviacion"), 40):
        fallas.append("Revisá ej3_desviacion: escribí la desviación, "
                      "su motivo y su efecto.")
    if not _texto_ok(ns.get("ej3_justificacion"), 80):
        fallas.append("Revisá ej3_justificacion: escribí al menos "
                      "80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): auditar un compendio incompleto."""
    nombres = ["ej4_letra_eval", "ej4_acepta", "ej4_auditoria"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_eval")):
        fallas.append("Revisá ej4_letra_eval: elegí A, B, C o D.")
    if _como_bool(ns.get("ej4_acepta")) is None:
        fallas.append("Revisá ej4_acepta: respondé True o False.")
    texto = ns.get("ej4_auditoria")
    if not isinstance(texto, str) or "___" in texto:
        fallas.append("Revisá ej4_auditoria: escribí la auditoría.")
    else:
        palabras = len(texto.split())
        if not 150 <= palabras <= 400:
            fallas.append("Revisá ej4_auditoria: escribí entre 180 y "
                          "350 palabras.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
