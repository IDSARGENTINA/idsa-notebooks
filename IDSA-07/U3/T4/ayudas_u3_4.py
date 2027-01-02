"""Ayudas del notebook IDSA-07 U3.4 · Tests t, chi-cuadrado y proporciones.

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
    """Ejercicio 1: rangos, sumas y Mann-Whitney Norte–Centro."""
    nombres = ["ej1_rango_2", "ej1_rango_3", "ej1_rango_4", "ej1_rango_5",
        "ej1_suma_norte", "ej1_suma_centro", "ej1_suma_sur",
        "ej1_U_norte_centro", "ej1_p_norte_centro", "ej1_A_norte_centro",
        "ej1_decision", "ej1_letra_direccion", "ej1_letra_metodo",
        "ej1_supuestos"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in nombres[:8]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": usá un número no negativo.")
    for k in ["ej1_p_norte_centro", "ej1_A_norte_centro"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": valor entre 0 y 1.")
    if not _decision_valida(ns.get("ej1_decision")):
        fallas.append("Revisá ej1_decision: rechazar o no rechazar.")
    for k in ["ej1_letra_direccion", "ej1_letra_metodo"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_supuestos"), 50):
        fallas.append("Revisá ej1_supuestos: al menos 50 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: Kruskal-Wallis global corregido por empates."""
    nombres = ["ej2_H_sin_corregir", "ej2_C_empates", "ej2_H", "ej2_gl",
        "ej2_p", "ej2_epsilon2", "ej2_decision", "ej2_letra_lectura",
        "ej2_interpretacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_H_sin_corregir", "ej2_H"]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": H no negativo.")
    if not _en_rango(ns.get("ej2_C_empates"), 0, 1):
        fallas.append("Revisá ej2_C_empates: entre 0 y 1.")
    for k in ["ej2_p", "ej2_epsilon2"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": entre 0 y 1.")
    if not _entero_positivo(ns.get("ej2_gl")):
        fallas.append("Revisá ej2_gl: entero positivo.")
    if not _decision_valida(ns.get("ej2_decision")):
        fallas.append("Revisá ej2_decision: rechazar o no rechazar.")
    if not _opcion_valida(ns.get("ej2_letra_lectura")):
        fallas.append("Revisá ej2_letra_lectura: A, B, C o D.")
    if not _texto_ok(ns.get("ej2_interpretacion"), 80):
        fallas.append("Revisá ej2_interpretacion: al menos 80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: tres pares, Bonferroni, Holm, A y decisiones."""
    nombres = ["ej3_U_norte_centro", "ej3_U_norte_sur", "ej3_U_centro_sur",
        "ej3_p_norte_centro", "ej3_p_norte_sur", "ej3_p_centro_sur",
        "ej3_A_norte_centro", "ej3_A_norte_sur", "ej3_A_centro_sur",
        "ej3_m", "ej3_alpha_bonferroni", "ej3_p_bonf_norte_centro",
        "ej3_p_bonf_norte_sur", "ej3_p_bonf_centro_sur",
        "ej3_p_holm_norte_centro", "ej3_p_holm_norte_sur",
        "ej3_p_holm_centro_sur", "ej3_rechaza_holm_norte_centro",
        "ej3_rechaza_holm_norte_sur", "ej3_rechaza_holm_centro_sur",
        "ej3_rechaza_bonf_norte_centro", "ej3_rechaza_bonf_norte_sur",
        "ej3_rechaza_bonf_centro_sur", "ej3_mismas_decisiones",
        "ej3_letra_ajuste", "ej3_interpretacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in nombres[:3]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": U no negativo.")
    for k in nombres[3:9] + nombres[11:17]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": valor entre 0 y 1.")
    for k in ["ej3_m", "ej3_alpha_bonferroni"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": número positivo.")
    if not _entero_positivo(ns.get("ej3_m")):
        fallas.append("Revisá ej3_m: entero positivo.")
    for k in nombres[17:24]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_ajuste")):
        fallas.append("Revisá ej3_letra_ajuste: A, B, C o D.")
    if not _texto_ok(ns.get("ej3_interpretacion"), 80):
        fallas.append("Revisá ej3_interpretacion: al menos 80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar el informe y reescribir la conclusión."""
    booleanos = ["ej4_global_no_identifica_pares", "ej4_nc_no_prueba_igualdad",
        "ej4_holm_ns_rechaza", "ej4_holm_cs_rechaza", "ej4_holm_nc_rechaza",
        "ej4_todos_pares_difieren", "ej4_sur_difiere_ambos_holm",
        "ej4_causal", "ej4_generaliza"]
    nombres = ["ej4_letra_evaluacion"] + booleanos + ["ej4_reescritura",
        "ej4_limites"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in booleanos:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej4_letra_evaluacion")):
        fallas.append("Revisá ej4_letra_evaluacion: A, B, C o D.")
    if not _texto_ok(ns.get("ej4_reescritura"), 140):
        fallas.append("Revisá ej4_reescritura: al menos 140 caracteres.")
    if not _texto_ok(ns.get("ej4_limites"), 70):
        fallas.append("Revisá ej4_limites: al menos 70 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
