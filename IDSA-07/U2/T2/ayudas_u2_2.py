"""Ayudas del notebook IDSA-07 U2.2 · Distribución muestral y CLT.

Validación formal: presencia, tipo, estructura, longitudes y rangos. No
contiene respuestas ni valores esperados: la corrección de las respuestas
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
        _reportar(
            False,
            "",
            "Completá los ___ del Ejercicio " + ejercicio
            + " y volvé a ejecutar. Faltan: " + ", ".join(faltan) + ".",
        )
        return False
    return True


def _sin_acentos(texto):
    return "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )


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
    """Ejercicio 1: formato de distribución muestral y simulación."""
    nombres = ["ej1_letra_distribucion", "ej1_centro_ambas",
        "ej1_dispersion_datos", "ej1_dispersion_medias_n10",
        "ej1_dispersion_medias_n40", "ej1_original_es_normal",
        "ej1_muestras_simuladas", "ej1_mas_simetricas",
        "ej1_con_reemplazo"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej1_letra_distribucion")):
        fallas.append("Revisá ej1_letra_distribucion: elegí A, B, C o D.")
    if _numero(ns.get("ej1_centro_ambas")) is None:
        fallas.append("Revisá ej1_centro_ambas: usá un número.")
    for k in ["ej1_dispersion_datos", "ej1_dispersion_medias_n10",
              "ej1_dispersion_medias_n40"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _entero_positivo(ns.get("ej1_muestras_simuladas")):
        fallas.append("Revisá ej1_muestras_simuladas: usá un entero "
                      "positivo.")
    for k in ["ej1_original_es_normal", "ej1_mas_simetricas",
              "ej1_con_reemplazo"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato de errores estándar y varianzas de la media."""
    nombres = ["ej2_ee_media_n25", "ej2_ee_media_n100",
        "ej2_ee_media_n40", "ej2_ee_media_n160",
        "ej2_var_media_n40", "ej2_var_media_n160",
        "ej2_factor_n_para_mitad_ee", "ej2_sigma_es_ee",
        "ej2_duplicar_n_divide_ee_por_2", "ej2_letra_error_estandar"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_ee_media_n25", "ej2_ee_media_n100", "ej2_ee_media_n40",
              "ej2_ee_media_n160", "ej2_var_media_n40",
              "ej2_var_media_n160"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _entero_positivo(ns.get("ej2_factor_n_para_mitad_ee")):
        fallas.append("Revisá ej2_factor_n_para_mitad_ee: usá un entero "
                      "positivo.")
    for k in ["ej2_sigma_es_ee", "ej2_duplicar_n_divide_ee_por_2"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_error_estandar")):
        fallas.append("Revisá ej2_letra_error_estandar: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de condiciones del CLT y probabilidades."""
    nombres = ["ej3_requiere_normalidad", "ej3_requiere_independencia",
        "ej3_requiere_varianza_finita", "ej3_normal_exacta_n40",
        "ej3_aproximacion_razonable_n40", "ej3_z20", "ej3_z19",
        "ej3_prob_le20", "ej3_prob_le19", "ej3_central_inf",
        "ej3_central_sup", "ej3_tramo_central_es_ic", "ej3_letra_clt"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_requiere_normalidad", "ej3_requiere_independencia",
              "ej3_requiere_varianza_finita", "ej3_normal_exacta_n40",
              "ej3_aproximacion_razonable_n40",
              "ej3_tramo_central_es_ic"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej3_z20", "ej3_z19"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej3_prob_le20", "ej3_prob_le19"]:
        if not _en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá una probabilidad entre 0 y 1.")
    lo = _numero(ns.get("ej3_central_inf"))
    hi = _numero(ns.get("ej3_central_sup"))
    if lo is None or hi is None:
        fallas.append("Revisá los extremos del tramo central: usá números.")
    elif lo >= hi:
        fallas.append("Revisá el tramo central: el extremo inferior debe "
                      "ser menor que el superior.")
    if not _opcion_valida(ns.get("ej3_letra_clt")):
        fallas.append("Revisá ej3_letra_clt: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato del cálculo para una proporción."""
    nombres = ["ej4_p", "ej4_n", "ej4_ee_prop", "ej4_np", "ej4_nq",
        "ej4_cumple_condicion", "ej4_z060", "ej4_prob_le060",
        "ej4_es_intervalo_confianza", "ej4_letra_interpretacion",
        "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _en_rango(ns.get("ej4_p"), 0, 1):
        fallas.append("Revisá ej4_p: usá una proporción entre 0 y 1.")
    if not _entero_positivo(ns.get("ej4_n")):
        fallas.append("Revisá ej4_n: usá un entero positivo.")
    for k in ["ej4_ee_prop", "ej4_np", "ej4_nq"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if _numero(ns.get("ej4_z060")) is None:
        fallas.append("Revisá ej4_z060: usá un número.")
    if not _en_rango(ns.get("ej4_prob_le060"), 0, 1):
        fallas.append("Revisá ej4_prob_le060: usá una probabilidad entre 0 y 1.")
    for k in ["ej4_cumple_condicion", "ej4_es_intervalo_confianza"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej4_letra_interpretacion")):
        fallas.append("Revisá ej4_letra_interpretacion: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 80):
        fallas.append("Revisá ej4_explicacion_final: escribí una explicación "
                      "de al menos 80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
