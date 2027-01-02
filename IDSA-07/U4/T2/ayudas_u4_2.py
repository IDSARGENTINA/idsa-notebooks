"""Ayudas del notebook IDSA-07 U4.2 · Supuestos y diagnóstico.

Validación formal: presencia, tipo, estructura, longitudes, rangos, opción
A–D y coherencia básica. No contiene respuestas ni valores esperados: la
corrección de las respuestas vive en el validador privado de build, fuera
del repo público. Incluye el formateador con coma decimal.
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


def _texto_ok(valor, minimo=30, maximo=4000):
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
        x = float(str(valor).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _entero_positivo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x > 0


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _sucursal_valida(valor):
    m = re.fullmatch(r"s(\d{1,2})(?:\s+.*)?", _texto(valor))
    return bool(m) and 1 <= int(m.group(1)) <= 10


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


def verificar_ej1(ns):
    """Ejercicio 1: residuos y diagnóstico gráfico del modelo lineal."""
    nombres = ["ej1_n", "ej1_p", "ej1_gl", "ej1_r2", "ej1_r2_ajustado",
               "ej1_s", "ej1_resid_max", "ej1_resid_max_suc",
               "ej1_resid_est_min", "ej1_resid_est_max", "ej1_corr_abs",
               "ej1_letra_graficos", "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_n", "ej1_p", "ej1_gl"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej1_r2", "ej1_r2_ajustado"]:
        x = _numero(ns.get(k))
        if x is None or not (0 <= x <= 1):
            fallas.append("Revisá " + k + ": es una proporción entre 0 y 1.")
    for k in ["ej1_s", "ej1_resid_max"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _sucursal_valida(ns.get("ej1_resid_max_suc")):
        fallas.append("Revisá ej1_resid_max_suc: usá el código S1…S10.")
    for k in ["ej1_resid_est_min", "ej1_resid_est_max", "ej1_corr_abs"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    xl = _numero(ns.get("ej1_resid_est_min"))
    xu = _numero(ns.get("ej1_resid_est_max"))
    if xl is not None and xu is not None and not xl < xu:
        fallas.append("Revisá los residuos estandarizados: el mínimo debe "
                      "ser menor que el máximo.")
    xc = _numero(ns.get("ej1_corr_abs"))
    if xc is not None and not (0 <= xc <= 1):
        fallas.append("Revisá ej1_corr_abs: está entre 0 y 1.")
    if not _opcion_valida(ns.get("ej1_letra_graficos")):
        fallas.append("Revisá ej1_letra_graficos: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_justificacion"), 30):
        fallas.append("Revisá ej1_justificacion: escribí al menos "
                      "30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: apalancamiento, Cook y VIF."""
    nombres = ["ej2_h_max", "ej2_h_max_suc", "ej2_h_umbral",
               "ej2_cook_max", "ej2_cook_max_suc", "ej2_vif",
               "ej2_corr_pred", "ej2_letra_infl", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k, lo, hi in [("ej2_h_max", 0, 1), ("ej2_h_umbral", 0, 1),
                      ("ej2_corr_pred", -1, 1)]:
        x = _numero(ns.get(k))
        if x is None or not (lo <= x <= hi):
            fallas.append("Revisá " + k + ": usá un número en el rango "
                          "correspondiente.")
    x = _numero(ns.get("ej2_h_umbral"))
    if x is not None and x == 0:
        fallas.append("Revisá ej2_h_umbral: el umbral debe ser positivo.")
    x = _numero(ns.get("ej2_cook_max"))
    if x is None or x < 0:
        fallas.append("Revisá ej2_cook_max: usá un número no negativo.")
    x = _numero(ns.get("ej2_vif"))
    if x is None or x < 1:
        fallas.append("Revisá ej2_vif: el VIF es al menos 1.")
    if not _sucursal_valida(ns.get("ej2_h_max_suc")):
        fallas.append("Revisá ej2_h_max_suc: usá el código S1…S10.")
    if not _sucursal_valida(ns.get("ej2_cook_max_suc")):
        fallas.append("Revisá ej2_cook_max_suc: usá el código S1…S10.")
    if not _opcion_valida(ns.get("ej2_letra_infl")):
        fallas.append("Revisá ej2_letra_infl: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 30):
        fallas.append("Revisá ej2_justificacion: escribí al menos "
                      "30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: diagnóstico del modelo logístico."""
    nombres = ["ej3_n", "ej3_eventos", "ej3_parametros",
               "ej3_eventos_por_parametro", "ej3_celda_min",
               "ej3_celda_max", "ej3_prob_presencial",
               "ej3_prob_telefonico", "ej3_prob_en_linea",
               "ej3_hay_separacion", "ej3_saturado",
               "ej3_letra_calibracion", "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_n", "ej3_eventos", "ej3_parametros",
              "ej3_celda_min", "ej3_celda_max"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    x = _numero(ns.get("ej3_eventos_por_parametro"))
    if x is None or x <= 0:
        fallas.append("Revisá ej3_eventos_por_parametro: usá un número "
                      "positivo.")
    for k in ["ej3_prob_presencial", "ej3_prob_telefonico",
              "ej3_prob_en_linea"]:
        x = _numero(ns.get(k))
        if x is None or not (0 <= x <= 1):
            fallas.append("Revisá " + k + ": es una probabilidad entre 0 y 1.")
    xi = _numero(ns.get("ej3_celda_min"))
    xs = _numero(ns.get("ej3_celda_max"))
    if xi is not None and xs is not None and not xi <= xs:
        fallas.append("Revisá ej3_celda_min y ej3_celda_max: el mínimo debe "
                      "ser menor o igual que el máximo.")
    for k in ["ej3_hay_separacion", "ej3_saturado"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_calibracion")):
        fallas.append("Revisá ej3_letra_calibracion: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_justificacion"), 30):
        fallas.append("Revisá ej3_justificacion: escribí al menos "
                      "30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: decidir si el modelo sirve para asignar presupuesto."""
    nombres = ["ej4_letra_eval", "ej4_autoriza_presupuesto",
               "ej4_es_causal", "ej4_accion", "ej4_conclusion"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_eval")):
        fallas.append("Revisá ej4_letra_eval: elegí A, B, C o D.")
    for k in ["ej4_autoriza_presupuesto", "ej4_es_causal"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _texto_ok(ns.get("ej4_accion"), 40):
        fallas.append("Revisá ej4_accion: proponé una acción, con al menos "
                      "40 caracteres.")
    if not _texto_ok(ns.get("ej4_conclusion"), 40):
        fallas.append("Revisá ej4_conclusion: escribí una conclusión, con "
                      "al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
