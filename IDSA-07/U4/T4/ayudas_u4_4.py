"""Ayudas del notebook IDSA-07 U4.4 · Tests t, chi-cuadrado y proporciones.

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


def _entero(valor):
    x = _numero(valor)
    return x is not None and x.is_integer()


def _entero_positivo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x > 0


def _en_rango(valor, minimo, maximo):
    x = _numero(valor)
    return x is not None and minimo <= x <= maximo


def _vector_numerico(valor, largo):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    return len(v) == largo and all(_numero(x) is not None for x in v)


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _decision_valida(valor):
    t = " ".join(_texto(valor).replace("_", " ").split())
    t = t.replace("h 0", "h0").replace("h0", "").strip().strip(".")
    return t in ("rechazar", "no rechazar")


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: efecto, IC, p y d de Cohen."""
    nombres = ["ej1_media_control", "ej1_media_tratamiento", "ej1_diferencia",
        "ej1_ic_inf", "ej1_ic_sup", "ej1_p", "ej1_sd_pooled", "ej1_d",
        "ej1_d_abs", "ej1_p_es_magnitud", "ej1_ic_es_probabilidad",
        "ej1_ic_contiene_cero", "ej1_letra_d", "ej1_interpretacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in nombres[:9]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if not _en_rango(ns.get("ej1_p"), 0, 1):
        fallas.append("Revisá ej1_p: entre 0 y 1.")
    x = _numero(ns.get("ej1_sd_pooled"))
    if x is None or x <= 0:
        fallas.append("Revisá ej1_sd_pooled: número positivo.")
    for k in nombres[9:12]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej1_letra_d")):
        fallas.append("Revisá ej1_letra_d: A, B, C o D.")
    if not _texto_ok(ns.get("ej1_interpretacion"), 100):
        fallas.append("Revisá ej1_interpretacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: comparación del IC con umbrales."""
    nombres = ["ej2_umbral_espera", "ej2_umbral_sat_pp",
        "ej2_punto_supera_umbral", "ej2_ic_permite_umbral",
        "ej2_menor_reduccion_compatible", "ej2_mayor_reduccion_compatible",
        "ej2_sat_dif_pp", "ej2_sat_ic_inf_pp", "ej2_sat_ic_sup_pp",
        "ej2_sat_ic_incluye_cero", "ej2_sat_ic_incluye_umbral",
        "ej2_sat_permite_umbral", "ej2_umbral_alt5",
        "ej2_alt5_punto_supera", "ej2_alt5_ic_permite",
        "ej2_letra_umbral", "ej2_interpretacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_umbral_espera", "ej2_umbral_sat_pp",
              "ej2_menor_reduccion_compatible", "ej2_mayor_reduccion_compatible",
              "ej2_sat_dif_pp", "ej2_sat_ic_inf_pp", "ej2_sat_ic_sup_pp",
              "ej2_umbral_alt5"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej2_punto_supera_umbral", "ej2_ic_permite_umbral",
        "ej2_sat_ic_incluye_cero", "ej2_sat_ic_incluye_umbral",
        "ej2_sat_permite_umbral", "ej2_alt5_punto_supera",
        "ej2_alt5_ic_permite"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej2_letra_umbral")):
        fallas.append("Revisá ej2_letra_umbral: A, B, C o D.")
    if not _texto_ok(ns.get("ej2_interpretacion"), 100):
        fallas.append("Revisá ej2_interpretacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: no significativo, potencia y RTC."""
    nombres = ["ej3_sat_p", "ej3_sat_ic_inf_pp", "ej3_sat_ic_sup_pp",
        "ej3_no_significativo_es_ausencia", "ej3_secundario", "ej3_potencia",
        "ej3_or", "ej3_or_es_rr", "ej3_rtc_n_control",
        "ej3_rtc_n_tratamiento", "ej3_rtc_diferencia", "ej3_rtc_ic_inf",
        "ej3_rtc_ic_sup", "ej3_rtc_p", "ej3_rtc_d", "ej3_rtc_umbral",
        "ej3_rtc_cumple_umbral", "ej3_rtc_umbral_alt",
        "ej3_rtc_alt_cumple_umbral", "ej3_rtc_umbral_alt01",
        "ej3_rtc_alt01_cumple", "ej3_rtc_concluyente_umbral",
        "ej3_letra_rtc", "ej3_interpretacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    numeros = [0,1,2,5,6,8,9,10,11,12,13,14,15,17,19]
    for i in numeros:
        if _numero(ns.get(nombres[i])) is None:
            fallas.append("Revisá " + nombres[i] + ": usá un número.")
    for i in [3,4,7,16,18,20,21]:
        if _como_bool(ns.get(nombres[i])) is None:
            fallas.append("Revisá " + nombres[i] + ": True o False.")
    if not _opcion_valida(ns.get("ej3_letra_rtc")):
        fallas.append("Revisá ej3_letra_rtc: A, B, C o D.")
    if not _texto_ok(ns.get("ej3_interpretacion"), 100):
        fallas.append("Revisá ej3_interpretacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar y recomendar con condición y límite."""
    booleanos = ["ej4_a_valida", "ej4_b_valida",
        "ej4_no_significativo_es_ausencia", "ej4_significativo_es_importante",
        "ej4_cumple_umbral", "ej4_costo_equidad",
        "ej4_decision_condicional", "ej4_puede_adoptar_toda_red",
        "ej4_requiere_mas_evidencia"]
    nombres = booleanos + ["ej4_letra_evaluacion", "ej4_reescritura",
        "ej4_recomendacion", "ej4_limites"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in booleanos:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej4_letra_evaluacion")):
        fallas.append("Revisá ej4_letra_evaluacion: A, B, C o D.")
    for k in ["ej4_reescritura", "ej4_recomendacion", "ej4_limites"]:
        if not _texto_ok(ns.get(k), 100):
            fallas.append("Revisá " + k + ": al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
