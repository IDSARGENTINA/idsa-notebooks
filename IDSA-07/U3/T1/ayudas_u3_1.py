"""Ayudas del notebook IDSA-07 U3.1 · Lógica del test, p-valor y errores.

Validación formal: presencia, tipo, estructura, rangos y coherencia básica.
No contiene respuestas ni valores esperados: la corrección de las respuestas
vive en el validador privado de build, fuera del repo público.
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
    """Imprime el resultado; en modo validación corta si algo no cierra."""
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


def _decision_valida(valor):
    t = _texto(valor).strip().strip(".").replace("_", " ")
    t = " ".join(t.split())
    return t in ("rechazar", "rechazar h0", "rechazar h 0",
                 "no rechazar", "no rechazar h0", "no rechazar h 0")


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _celda_valida(valor):
    t = _texto(valor).strip().strip(".").replace("-", "_").replace(" ", "_")
    return t in ("correcta", "tipo_1", "tipo_i", "tipo1", "tipo_i",
                 "tipo_2", "tipo_ii", "tipo2")


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: formato de hipótesis, estadístico y decisiones."""
    nombres = ["ej1_letra_hipotesis", "ej1_mu0", "ej1_xbarra",
        "ej1_sigma", "ej1_n", "ej1_ee", "ej1_z", "ej1_p_bilateral",
        "ej1_decision_alpha10", "ej1_decision_alpha05",
        "ej1_z_h0_186", "ej1_p_bilateral_186",
        "ej1_p_una_cola", "ej1_decision_alpha01",
        "ej1_decision_una_cola_alpha05", "ej1_diferencia"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_mu0", "ej1_xbarra", "ej1_sigma", "ej1_ee",
              "ej1_diferencia"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej1_sigma", "ej1_ee"]:
        x = _numero(ns.get(k))
        if x is not None and x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _entero_positivo(ns.get("ej1_n")):
        fallas.append("Revisá ej1_n: usá un entero positivo.")
    for k in ["ej1_z", "ej1_z_h0_186"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej1_p_bilateral", "ej1_p_bilateral_186",
              "ej1_p_una_cola"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k
                          + ": usá una probabilidad entre 0 y 1.")
    for k in ["ej1_decision_alpha10", "ej1_decision_alpha05",
              "ej1_decision_alpha01", "ej1_decision_una_cola_alpha05"]:
        if not _decision_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí rechazar o no rechazar.")
    if not _opcion_valida(ns.get("ej1_letra_hipotesis")):
        fallas.append("Revisá ej1_letra_hipotesis: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato de interpretación del p-valor."""
    nombres = ["ej2_letra_pvalor", "ej2_es_prob_h0",
        "ej2_es_prob_datos_bajo_h0", "ej2_alpha_umbral_previo",
        "ej2_p_cambia_si_alpha_cambia", "ej2_p_no_es_tamano_efecto",
        "ej2_letra_p954", "ej2_p_es_prob_error_tipo1",
        "ej2_afirmacion_correcta", "ej2_afirmacion_incorrecta",
        "ej2_correccion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_letra_pvalor", "ej2_letra_p954"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    for k in ["ej2_es_prob_h0", "ej2_es_prob_datos_bajo_h0",
              "ej2_alpha_umbral_previo", "ej2_p_cambia_si_alpha_cambia",
              "ej2_p_no_es_tamano_efecto", "ej2_p_es_prob_error_tipo1"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k, minimo in [("ej2_afirmacion_correcta", 25),
                      ("ej2_afirmacion_incorrecta", 25),
                      ("ej2_correccion", 50)]:
        if not _texto_ok(ns.get(k), minimo):
            fallas.append("Revisá " + k + ": escribí una explicación.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de errores tipo I/II y potencia."""
    nombres = ["ej3_celda_h0_verdadera_no_rechaza",
        "ej3_celda_h0_verdadera_rechaza", "ej3_celda_h0_falsa_no_rechaza",
        "ej3_celda_h0_falsa_rechaza", "ej3_alpha_tasa_tipo1",
        "ej3_beta_mu20_n40", "ej3_potencia_mu20_n40", "ej3_beta_es_p",
        "ej3_potencia_es_prob_rechazar_alt", "ej3_potencia_es_1_menos_beta",
        "ej3_bajar_alpha_suele_aumentar_beta",
        "ej3_aumentar_n_puede_aumentar_potencia", "ej3_alpha_es_beta",
        "ej3_letra_errores", "ej3_falso_positivo_caso",
        "ej3_falso_negativo_caso"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_celda_h0_verdadera_no_rechaza",
              "ej3_celda_h0_verdadera_rechaza",
              "ej3_celda_h0_falsa_no_rechaza",
              "ej3_celda_h0_falsa_rechaza"]:
        if not _celda_valida(ns.get(k)):
            fallas.append("Revisá " + k
                          + ": usá tipo_1, tipo_2 o correcta.")
    for k in ["ej3_alpha_tasa_tipo1", "ej3_beta_mu20_n40",
              "ej3_potencia_mu20_n40"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá un valor entre 0 y 1.")
    for k in ["ej3_beta_es_p", "ej3_potencia_es_prob_rechazar_alt",
              "ej3_potencia_es_1_menos_beta",
              "ej3_bajar_alpha_suele_aumentar_beta",
              "ej3_aumentar_n_puede_aumentar_potencia", "ej3_alpha_es_beta"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_errores")):
        fallas.append("Revisá ej3_letra_errores: elegí A, B, C o D.")
    for k in ["ej3_falso_positivo_caso", "ej3_falso_negativo_caso"]:
        if not _texto_ok(ns.get(k), 30):
            fallas.append("Revisá " + k + ": explicá el caso en al menos "
                          "30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de evaluación de la conclusión."""
    nombres = ["ej4_diferencia_observada", "ej4_unidad_diferencia",
        "ej4_p_es_prob_h0_falsa", "ej4_p_mide_tamano_efecto",
        "ej4_rechazo_prueba_causalidad", "ej4_rechazo_prueba_relevancia",
        "ej4_muestra_es_observacional", "ej4_decision_alpha05",
        "ej4_decision_alpha01", "ej4_letra_conclusion",
        "ej4_letra_causalidad", "ej4_explicacion_final", "ej4_n",
        "ej4_xbarra"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_diferencia_observada", "ej4_xbarra"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if not _entero_positivo(ns.get("ej4_n")):
        fallas.append("Revisá ej4_n: usá un entero positivo.")
    if not _texto_ok(ns.get("ej4_unidad_diferencia"), 2):
        fallas.append("Revisá ej4_unidad_diferencia: escribí la unidad.")
    for k in ["ej4_p_es_prob_h0_falsa", "ej4_p_mide_tamano_efecto",
              "ej4_rechazo_prueba_causalidad",
              "ej4_rechazo_prueba_relevancia",
              "ej4_muestra_es_observacional"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_decision_alpha05", "ej4_decision_alpha01"]:
        if not _decision_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí rechazar o no rechazar.")
    for k in ["ej4_letra_conclusion", "ej4_letra_causalidad"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 120):
        fallas.append("Revisá ej4_explicacion_final: escribí una explicación "
                      "de al menos 120 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
