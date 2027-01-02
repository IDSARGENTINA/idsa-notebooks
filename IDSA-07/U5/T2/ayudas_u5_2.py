"""Ayudas del notebook IDSA-07 U5.2 · Tests t, chi-cuadrado y proporciones.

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
    """Ejercicio 1: esqueleto, evidencia y resumen ejecutivo."""
    nombres = ["ej1_letra_alternativa", "ej1_umbral_espera",
        "ej1_umbral_sat_pp", "ej1_dif_espera", "ej1_ic_espera_inf",
        "ej1_ic_espera_sup", "ej1_p_espera", "ej1_dif_sat_pp",
        "ej1_ic_sat_inf_pp", "ej1_ic_sat_sup_pp", "ej1_p_satisfaccion",
        "ej1_potencia", "ej1_or", "ej1_or_es_rr", "ej1_primario_espera",
        "ej1_secundario_exploratorio", "ej1_puntual_supera_umbral",
        "ej1_ic_permite_umbral", "ej1_esqueleto", "ej1_resumen"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in nombres[1:13]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej1_p_espera", "ej1_p_satisfaccion", "ej1_potencia"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": valor entre 0 y 1.")
    if _numero(ns.get("ej1_or")) is not None and _numero(ns.get("ej1_or")) <= 0:
        fallas.append("Revisá ej1_or: número positivo.")
    for k in nombres[13:18]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej1_letra_alternativa")):
        fallas.append("Revisá ej1_letra_alternativa: A, B, C o D.")
    if not _texto_ok(ns.get("ej1_esqueleto"), 80):
        fallas.append("Revisá ej1_esqueleto: al menos 80 caracteres.")
    t = ns.get("ej1_resumen")
    if not isinstance(t, str) or not (100 <= len(t.split()) <= 140):
        fallas.append("Revisá ej1_resumen: 100 a 140 palabras.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: matriz R1–R7, costo y equidad."""
    nombres = ["ej2_probabilidad_cualitativa", "ej2_prob_R1", "ej2_imp_R1",
        "ej2_prob_R2", "ej2_imp_R2", "ej2_prob_R3", "ej2_imp_R3",
        "ej2_prob_R4", "ej2_imp_R4", "ej2_prob_R5", "ej2_imp_R5",
        "ej2_prob_R6", "ej2_imp_R6", "ej2_prob_R7", "ej2_imp_R7",
        "ej2_matriz", "ej2_prioritarios", "ej2_justificacion",
        "ej2_costo_faltante", "ej2_presupuesto_inventado", "ej2_costo",
        "ej2_equidad", "ej2_letra_costo"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_probabilidad_cualitativa", "ej2_costo_faltante",
              "ej2_presupuesto_inventado"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    for k in nombres[1:15]:
        if not _texto_ok(ns.get(k), 3):
            fallas.append("Revisá " + k + ": escribí el nivel.")
    if not _texto_ok(ns.get("ej2_matriz"), 300):
        fallas.append("Revisá ej2_matriz: al menos 300 caracteres.")
    if not _texto_ok(ns.get("ej2_prioritarios"), 3):
        fallas.append("Revisá ej2_prioritarios.")
    if not _texto_ok(ns.get("ej2_justificacion"), 60):
        fallas.append("Revisá ej2_justificacion: al menos 60 caracteres.")
    for k in ["ej2_costo", "ej2_equidad"]:
        if not _texto_ok(ns.get(k), 60):
            fallas.append("Revisá " + k + ": al menos 60 caracteres.")
    if not _opcion_valida(ns.get("ej2_letra_costo")):
        fallas.append("Revisá ej2_letra_costo: A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: tres reescrituras y evaluación del memo."""
    nombres = ["ej3_reescritura_a", "ej3_reescritura_b", "ej3_reescritura_c",
        "ej3_memo_omite_IC", "ej3_memo_lee_punto_como_umbral",
        "ej3_memo_falta_costo_equidad", "ej3_letra_evaluacion",
        "ej3_mejora_prioritaria"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in nombres[:3]:
        if not _texto_ok(ns.get(k), 80):
            fallas.append("Revisá " + k + ": al menos 80 caracteres.")
    for k in nombres[3:6]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej3_letra_evaluacion")):
        fallas.append("Revisá ej3_letra_evaluacion: A, B, C o D.")
    if not _texto_ok(ns.get("ej3_mejora_prioritaria"), 60):
        fallas.append("Revisá ej3_mejora_prioritaria: al menos 60 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: rúbrica y memo integrador Hito 2."""
    nombres = ["ej4_peso_c1", "ej4_peso_c2", "ej4_peso_c3", "ej4_peso_c4",
        "ej4_total", "ej4_aprobacion", "ej4_puntaje_c1", "ej4_puntaje_c2",
        "ej4_puntaje_c3", "ej4_puntaje_c4", "ej4_puntaje_total",
        "ej4_aprueba", "ej4_criterio_mejorar", "ej4_letra_mejora",
        "ej4_memo", "ej4_autoevaluacion"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in nombres[:11] + ["ej4_criterio_mejorar"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if _como_bool(ns.get("ej4_aprueba")) is None:
        fallas.append("Revisá ej4_aprueba: True o False.")
    if not _opcion_valida(ns.get("ej4_letra_mejora")):
        fallas.append("Revisá ej4_letra_mejora: A, B, C o D.")
    t = ns.get("ej4_memo")
    if not isinstance(t, str) or not (600 <= len(t.split()) <= 900):
        fallas.append("Revisá ej4_memo: el memo debe tener 600 a 900 palabras.")
    if not _texto_ok(ns.get("ej4_autoevaluacion"), 100):
        fallas.append("Revisá ej4_autoevaluacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
