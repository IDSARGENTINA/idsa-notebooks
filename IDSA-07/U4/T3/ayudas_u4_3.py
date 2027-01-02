"""Ayudas del notebook IDSA-07 U4.3 · Tests t, chi-cuadrado y proporciones.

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
    """Ejercicio 1: diseño, balance, ITT y potencia."""
    nombres = ["ej1_n_control", "ej1_n_tratamiento", "ej1_control_presencial",
        "ej1_control_telefonico", "ej1_control_enlinea",
        "ej1_tratamiento_presencial", "ej1_tratamiento_telefonico",
        "ej1_tratamiento_enlinea", "ej1_ids_duplicados", "ej1_faltantes",
        "ej1_itt", "ej1_balance_compatible_azar", "ej1_n_delta4_redondeado",
        "ej1_potencia_diseno", "ej1_n_delta3", "ej1_n_delta3_redondeado",
        "ej1_potencia_delta3_120", "ej1_unidad", "ej1_letra_diseno",
        "ej1_explicacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in nombres[:10] + nombres[12:17]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": usá un número no negativo.")
    for k in ["ej1_potencia_diseno", "ej1_potencia_delta3_120"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": potencia entre 0 y 1.")
    for k in ["ej1_itt", "ej1_balance_compatible_azar"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _texto_ok(ns.get("ej1_unidad"), 3):
        fallas.append("Revisá ej1_unidad: texto breve.")
    if not _opcion_valida(ns.get("ej1_letra_diseno")):
        fallas.append("Revisá ej1_letra_diseno: A, B, C o D.")
    if not _texto_ok(ns.get("ej1_explicacion"), 80):
        fallas.append("Revisá ej1_explicacion: al menos 80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: resultado primario de espera con Welch."""
    nombres = ["ej2_media_control", "ej2_media_tratamiento",
        "ej2_diferencia", "ej2_ee", "ej2_t", "ej2_gl", "ej2_p",
        "ej2_ic_inf", "ej2_ic_sup", "ej2_decision", "ej2_letra_lectura",
        "ej2_interpretacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in nombres[:9]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej2_ic_inf", "ej2_ic_sup"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if not _en_rango(ns.get("ej2_p"), 0, 1):
        fallas.append("Revisá ej2_p: entre 0 y 1.")
    if not _decision_valida(ns.get("ej2_decision")):
        fallas.append("Revisá ej2_decision: rechazar o no rechazar.")
    if not _opcion_valida(ns.get("ej2_letra_lectura")):
        fallas.append("Revisá ej2_letra_lectura: A, B, C o D.")
    if not _texto_ok(ns.get("ej2_interpretacion"), 100):
        fallas.append("Revisá ej2_interpretacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: satisfacción global y exploraciones En línea y Telefónico."""
    nombres = ["ej3_sat_control", "ej3_sat_tratamiento", "ej3_prop_control",
        "ej3_prop_tratamiento", "ej3_dif_prop", "ej3_ee_agrupada", "ej3_z",
        "ej3_p", "ej3_ee_no_agrupada", "ej3_ic_inf", "ej3_ic_sup",
        "ej3_decision", "ej3_secundario_exploratorio", "ej3_letra_secundario",
        "ej3_online_n_control", "ej3_online_n_tratamiento",
        "ej3_online_media_control", "ej3_online_media_tratamiento",
        "ej3_online_diferencia", "ej3_online_ee", "ej3_online_t",
        "ej3_online_gl", "ej3_online_p", "ej3_online_ic_inf",
        "ej3_online_ic_sup", "ej3_online_exploratorio", "ej3_tele_n_control",
        "ej3_tele_n_tratamiento", "ej3_tele_sat_control",
        "ej3_tele_sat_tratamiento", "ej3_tele_prop_control",
        "ej3_tele_prop_tratamiento", "ej3_tele_diferencia", "ej3_tele_z",
        "ej3_tele_p", "ej3_tele_ee_no_agrupada", "ej3_tele_ic_inf",
        "ej3_tele_ic_sup", "ej3_tele_exploratorio", "ej3_requiere_ajuste",
        "ej3_letra_exploratorio", "ej3_interpretacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    no_num = {"ej3_decision", "ej3_secundario_exploratorio",
        "ej3_letra_secundario", "ej3_online_exploratorio",
        "ej3_tele_exploratorio", "ej3_requiere_ajuste",
        "ej3_letra_exploratorio", "ej3_interpretacion"}
    fallas = []
    for k in nombres:
        if k not in no_num and _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    bools = ["ej3_secundario_exploratorio", "ej3_online_exploratorio",
             "ej3_tele_exploratorio", "ej3_requiere_ajuste"]
    for k in bools:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _decision_valida(ns.get("ej3_decision")):
        fallas.append("Revisá ej3_decision: rechazar o no rechazar.")
    for k in ["ej3_letra_secundario", "ej3_letra_exploratorio"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": A, B, C o D.")
    if not _texto_ok(ns.get("ej3_interpretacion"), 100):
        fallas.append("Revisá ej3_interpretacion: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar el memo y reescribirlo."""
    booleanos = ["ej4_alcance_general_valido", "ej4_secundario_confirma",
        "ej4_despliegue_valido", "ej4_primario_espera",
        "ej4_estudio_observacional", "ej4_causal_dentro_ensayo",
        "ej4_p_prueba_replicacion", "ej4_peeking_amenaza",
        "ej4_adherencia_itt_conserva", "ej4_sutva_supuesto",
        "ej4_perdidas_amenaza", "ej4_requiere_u44_relevancia"]
    nombres = ["ej4_letra_evaluacion"] + booleanos + ["ej4_reescritura",
        "ej4_amenazas"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in booleanos:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": True o False.")
    if not _opcion_valida(ns.get("ej4_letra_evaluacion")):
        fallas.append("Revisá ej4_letra_evaluacion: A, B, C o D.")
    if not _texto_ok(ns.get("ej4_reescritura"), 180):
        fallas.append("Revisá ej4_reescritura: al menos 180 caracteres.")
    if not _texto_ok(ns.get("ej4_amenazas"), 100):
        fallas.append("Revisá ej4_amenazas: al menos 100 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
