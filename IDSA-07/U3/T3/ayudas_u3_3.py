"""Ayudas del notebook IDSA-07 U3.3 · Tests t, chi-cuadrado y proporciones.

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
    """Ejercicio 1: formato de t de una media."""
    nombres = ["ej1_letra_t", "ej1_ee", "ej1_t", "ej1_gl", "ej1_p",
        "ej1_decision", "ej1_diferencia", "ej1_supuestos"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_ee", "ej1_t", "ej1_diferencia"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej1_ee"]:
        x = _numero(ns.get(k))
        if x is not None and x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej1_gl"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if not _en_rango(ns.get("ej1_p"), 0, 1):
        fallas.append("Revisá ej1_p: usá una probabilidad entre 0 y 1.")
    if not _decision_valida(ns.get("ej1_decision")):
        fallas.append("Revisá ej1_decision: escribí rechazar o no rechazar.")
    if not _opcion_valida(ns.get("ej1_letra_t")):
        fallas.append("Revisá ej1_letra_t: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_supuestos"), 50):
        fallas.append("Revisá ej1_supuestos: escribí al menos 50 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato del t de Welch P–O."""
    nombres = ["ej2_letra_welch", "ej2_diferencia", "ej2_ee", "ej2_t",
        "ej2_gl", "ej2_p", "ej2_decision", "ej2_supone_varianzas_iguales",
        "ej2_interpretacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_diferencia", "ej2_ee", "ej2_t"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej2_ee", "ej2_gl"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _en_rango(ns.get("ej2_p"), 0, 1):
        fallas.append("Revisá ej2_p: usá una probabilidad entre 0 y 1.")
    if not _decision_valida(ns.get("ej2_decision")):
        fallas.append("Revisá ej2_decision: escribí rechazar o no rechazar.")
    if _como_bool(ns.get("ej2_supone_varianzas_iguales")) is None:
        fallas.append("Revisá ej2_supone_varianzas_iguales: True o False.")
    if not _opcion_valida(ns.get("ej2_letra_welch")):
        fallas.append("Revisá ej2_letra_welch: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_interpretacion"), 60):
        fallas.append("Revisá ej2_interpretacion: al menos 60 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de proporciones y chi-cuadrado."""
    nombres = ["ej3_p_hat_presencial", "ej3_ee_una_prop", "ej3_z_una_prop",
        "ej3_p_una_prop", "ej3_decision_una_prop", "ej3_np0", "ej3_n1p0",
        "ej3_cumple_cond_prop", "ej3_diferencia_dos_prop",
        "ej3_z_dos_prop", "ej3_p_dos_prop",
        "ej3_decision_dos_prop", "ej3_p_agrupada", "ej3_ee_dos_prop",
        "ej3_chi2", "ej3_chi2_gl", "ej3_chi2_p", "ej3_chi2_esperadas",
        "ej3_chi2_esperada_min", "ej3_chi2_cumple_esperadas",
        "ej3_chi2_decision", "ej3_letra_prop", "ej3_letra_chi2",
        "ej3_interpretacion_chi2"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_p_hat_presencial", "ej3_p_una_prop", "ej3_p_dos_prop",
              "ej3_p_agrupada"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": proporción entre 0 y 1.")
    for k in ["ej3_ee_una_prop", "ej3_ee_dos_prop"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej3_z_una_prop", "ej3_z_dos_prop",
              "ej3_diferencia_dos_prop"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej3_np0", "ej3_n1p0", "ej3_chi2_esperada_min"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej3_chi2", "ej3_chi2_p"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    x = _numero(ns.get("ej3_chi2"))
    if x is not None and x < 0:
        fallas.append("Revisá ej3_chi2: no puede ser negativo.")
    if not _en_rango(ns.get("ej3_chi2_p"), 0, 1):
        fallas.append("Revisá ej3_chi2_p: probabilidad entre 0 y 1.")
    if not _entero_positivo(ns.get("ej3_chi2_gl")):
        fallas.append("Revisá ej3_chi2_gl: entero positivo.")
    if not _vector_numerico(ns.get("ej3_chi2_esperadas"), 4):
        fallas.append("Revisá ej3_chi2_esperadas: lista de 4 números.")
    for k in ["ej3_cumple_cond_prop", "ej3_chi2_cumple_esperadas"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej3_decision_una_prop", "ej3_decision_dos_prop",
              "ej3_chi2_decision"]:
        if not _decision_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí rechazar o no rechazar.")
    for k in ["ej3_letra_prop", "ej3_letra_chi2"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_interpretacion_chi2"), 50):
        fallas.append("Revisá ej3_interpretacion_chi2: al menos 50 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de evaluación de la afirmación sobre canales."""
    nombres = ["ej4_telefonico_menor_satisfaccion_muestra",
        "ej4_diferencia_proporcion_P_T", "ej4_diferencia_espera_P_T",
        "ej4_pregunta_asociacion_usa_chi2",
        "ej4_asociacion_prueba_causalidad",
        "ej4_asociacion_da_direccion",
        "ej4_asociacion_dice_que_par_difiere",
        "ej4_requiere_ajuste_multiples", "ej4_p_mide_tamano_efecto",
        "ej4_explica_espera", "ej4_significacion_implica_relevancia",
        "ej4_letra_eleccion", "ej4_letra_lectura",
        "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_diferencia_proporcion_P_T", "ej4_diferencia_espera_P_T"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej4_telefonico_menor_satisfaccion_muestra",
              "ej4_pregunta_asociacion_usa_chi2",
              "ej4_asociacion_prueba_causalidad",
              "ej4_asociacion_da_direccion",
              "ej4_asociacion_dice_que_par_difiere",
              "ej4_requiere_ajuste_multiples", "ej4_p_mide_tamano_efecto",
              "ej4_explica_espera", "ej4_significacion_implica_relevancia"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_letra_eleccion", "ej4_letra_lectura"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 140):
        fallas.append("Revisá ej4_explicacion_final: al menos 140 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
