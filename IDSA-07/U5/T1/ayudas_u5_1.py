"""Ayudas del notebook IDSA-07 U5.1 · Análisis inferencial completo.

Validación formal: presencia, tipo, estructura, longitudes, rangos, opción
A–D y coherencia básica. No contiene respuestas ni valores esperados: la
corrección vive en el validador privado de build. Incluye `___` y `con_coma`.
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


def _texto_ok(valor, minimo=30, maximo=6000):
    return (isinstance(valor, str) and "___" not in valor
            and minimo <= len(valor.strip()) <= maximo)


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
        t = str(valor).strip().replace(",", ".").replace("−", "-")
        x = float(t)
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
    """Formatea un número con coma decimal y punto de miles."""
    s = f"{valor:,.{decimales}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _prob(valor):
    x = _numero(valor)
    return x is not None and 0 <= x <= 1


def verificar_ej1(ns):
    """Ejercicio 1: pregunta, diseño y auditoría del A/B."""
    nombres = ["ej1_n_total", "ej1_n_control", "ej1_n_tratamiento",
               "ej1_ids_unicos", "ej1_faltantes", "ej1_itt",
               "ej1_semilla", "ej1_umbral_espera_min",
               "ej1_umbral_satisfaccion_pp", "ej1_control_presencial",
               "ej1_control_telefonico", "ej1_control_en_linea",
               "ej1_tratamiento_presencial", "ej1_tratamiento_telefonico",
               "ej1_tratamiento_en_linea", "ej1_letra_diseno",
               "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_n_total", "ej1_n_control", "ej1_n_tratamiento",
              "ej1_ids_unicos", "ej1_semilla"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if not _entero_no_negativo(ns.get("ej1_faltantes")):
        fallas.append("Revisá ej1_faltantes: usá un entero no negativo.")
    for k in ["ej1_umbral_espera_min", "ej1_umbral_satisfaccion_pp"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej1_control_presencial", "ej1_control_telefonico",
              "ej1_control_en_linea", "ej1_tratamiento_presencial",
              "ej1_tratamiento_telefonico", "ej1_tratamiento_en_linea"]:
        if not _entero_no_negativo(ns.get(k)):
            fallas.append("Revisá " + k + ": es un conteo entero.")
    if _como_bool(ns.get("ej1_itt")) is None:
        fallas.append("Revisá ej1_itt: respondé True o False.")
    if not _opcion_valida(ns.get("ej1_letra_diseno")):
        fallas.append("Revisá ej1_letra_diseno: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_justificacion"), 60):
        fallas.append("Revisá ej1_justificacion: escribí al menos "
                      "60 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: estimación e inferencia de los dos resultados."""
    nombres = ["ej2_media_control", "ej2_s_control",
               "ej2_media_tratamiento", "ej2_s_tratamiento",
               "ej2_diferencia_espera", "ej2_ee_espera",
               "ej2_t_welch", "ej2_gl_welch", "ej2_p_primario",
               "ej2_ic_espera_inf", "ej2_ic_espera_sup", "ej2_d_cohen",
               "ej2_prop_control", "ej2_prop_tratamiento",
               "ej2_diferencia_pp", "ej2_ic_sat_inf_pp",
               "ej2_ic_sat_sup_pp", "ej2_p_secundario", "ej2_or",
               "ej2_beta_or", "ej2_letra_efecto", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    numeros = ["ej2_media_control", "ej2_s_control",
               "ej2_media_tratamiento", "ej2_s_tratamiento",
               "ej2_diferencia_espera", "ej2_ee_espera", "ej2_t_welch",
               "ej2_gl_welch", "ej2_p_primario", "ej2_ic_espera_inf",
               "ej2_ic_espera_sup", "ej2_d_cohen", "ej2_prop_control",
               "ej2_prop_tratamiento", "ej2_diferencia_pp",
               "ej2_ic_sat_inf_pp", "ej2_ic_sat_sup_pp",
               "ej2_p_secundario", "ej2_or", "ej2_beta_or"]
    for k in numeros:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej2_s_control", "ej2_s_tratamiento", "ej2_ee_espera",
              "ej2_gl_welch", "ej2_or"]:
        x = _numero(ns.get(k))
        if x is not None and x <= 0:
            fallas.append("Revisá " + k + ": debe ser positivo.")
    for k in ["ej2_p_primario", "ej2_p_secundario"]:
        if not _prob(ns.get(k)):
            fallas.append("Revisá " + k + ": es una probabilidad.")
    for k in ["ej2_prop_control", "ej2_prop_tratamiento"]:
        if not _prob(ns.get(k)):
            fallas.append("Revisá " + k + ": es una proporción.")
    for a, b in [("ej2_ic_espera_inf", "ej2_ic_espera_sup"),
                 ("ej2_ic_sat_inf_pp", "ej2_ic_sat_sup_pp")]:
        xa, xb = _numero(ns.get(a)), _numero(ns.get(b))
        if xa is not None and xb is not None and not xa < xb:
            fallas.append("Revisá el IC: el extremo inferior debe ser "
                          "menor que el superior.")
    if not _opcion_valida(ns.get("ej2_letra_efecto")):
        fallas.append("Revisá ej2_letra_efecto: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 80):
        fallas.append("Revisá ej2_justificacion: escribí al menos "
                      "80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: diagnóstico, potencia y contexto."""
    nombres = ["ej3_delta_plan", "ej3_sigma_plan", "ej3_alpha",
               "ej3_n_requerido", "ej3_n_por_brazo", "ej3_potencia",
               "ej3_sumar_contextos", "ej3_contexto_u1_n",
               "ej3_contexto_u3_n", "ej3_letra_potencia",
               "ej3_letra_contexto", "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_delta_plan", "ej3_sigma_plan"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    x = _numero(ns.get("ej3_alpha"))
    if x is None or not (0 < x < 1):
        fallas.append("Revisá ej3_alpha: está entre 0 y 1.")
    for k in ["ej3_n_requerido", "ej3_n_por_brazo",
              "ej3_contexto_u1_n", "ej3_contexto_u3_n"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if not _prob(ns.get("ej3_potencia")):
        fallas.append("Revisá ej3_potencia: es una probabilidad.")
    if _como_bool(ns.get("ej3_sumar_contextos")) is None:
        fallas.append("Revisá ej3_sumar_contextos: respondé True o False.")
    for k in ["ej3_letra_potencia", "ej3_letra_contexto"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_justificacion"), 80):
        fallas.append("Revisá ej3_justificacion: escribí al menos "
                      "80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar y reescribir una conclusión."""
    nombres = ["ej4_letra_eval", "ej4_reescritura"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_eval")):
        fallas.append("Revisá ej4_letra_eval: elegí A, B, C o D.")
    texto = ns.get("ej4_reescritura")
    if not isinstance(texto, str) or "___" in texto:
        fallas.append("Revisá ej4_reescritura: escribí el texto corregido.")
    else:
        palabras = len(texto.split())
        if not 200 <= palabras <= 500:
            fallas.append("Revisá ej4_reescritura: escribí entre 250 y "
                          "400 palabras.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
