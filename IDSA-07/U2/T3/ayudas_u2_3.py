"""Ayudas del notebook IDSA-07 U2.3 · Intervalos de confianza para medias y proporciones.

Validación formal: presencia, tipo, estructura, longitudes, rangos, opción
A–D y coherencia básica. No contiene respuestas ni valores esperados: la
corrección de las respuestas vive en el validador privado de build, fuera
del repo público. Incluye el formateador con coma decimal que usan las
tablas del notebook.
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


def _unidad_min_ok(valor):
    t = _texto(valor).replace(" ", "")
    return "min" in t and len(t) <= 40


def _unidad_formal(valor):
    if not isinstance(valor, str):
        return False
    t = valor.strip()
    return 2 <= len(t) <= 50 and "___" not in t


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
    """Ejercicio 1: formato del IC de la media con t."""
    nombres = ["ej1_n", "ej1_xbarra", "ej1_s", "ej1_gl", "ej1_t",
               "ej1_ee", "ej1_margen", "ej1_li", "ej1_ls",
               "ej1_unidad", "ej1_letra_metodo", "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _entero_positivo(ns.get("ej1_n")):
        fallas.append("Revisá ej1_n: usá un entero positivo.")
    for k in ["ej1_xbarra", "ej1_s", "ej1_t", "ej1_ee", "ej1_margen"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if not _entero_positivo(ns.get("ej1_gl")):
        fallas.append("Revisá ej1_gl: usá un entero positivo.")
    xl = _numero(ns.get("ej1_li"))
    xu = _numero(ns.get("ej1_ls"))
    if xl is None or xu is None:
        fallas.append("Revisá ej1_li y ej1_ls: usá números.")
    elif not xl < xu:
        fallas.append("Revisá ej1_li y ej1_ls: el límite inferior debe "
                      "ser menor que el superior.")
    if not _unidad_min_ok(ns.get("ej1_unidad")):
        fallas.append("Revisá ej1_unidad: la unidad de la espera es min.")
    if not _opcion_valida(ns.get("ej1_letra_metodo")):
        fallas.append("Revisá ej1_letra_metodo: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_justificacion"), 30):
        fallas.append("Revisá ej1_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato del IC de Wald para la proporción."""
    nombres = ["ej2_n", "ej2_satisfechos", "ej2_phat", "ej2_ee", "ej2_z",
               "ej2_margen", "ej2_li", "ej2_ls", "ej2_n_phat",
               "ej2_n_1mphat", "ej2_cumple_condiciones",
               "ej2_letra_lectura", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_n", "ej2_satisfechos"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    xp = _numero(ns.get("ej2_phat"))
    if xp is None or not (0 < xp < 1):
        fallas.append("Revisá ej2_phat: usá una proporción entre 0 y 1.")
    for k in ["ej2_ee", "ej2_z", "ej2_margen"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    xl = _numero(ns.get("ej2_li"))
    xu = _numero(ns.get("ej2_ls"))
    if xl is None or xu is None:
        fallas.append("Revisá ej2_li y ej2_ls: usá números.")
    elif not xl < xu:
        fallas.append("Revisá ej2_li y ej2_ls: el límite inferior debe "
                      "ser menor que el superior.")
    for k in ["ej2_n_phat", "ej2_n_1mphat"]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": usá un número no negativo.")
    if _como_bool(ns.get("ej2_cumple_condiciones")) is None:
        fallas.append("Revisá ej2_cumple_condiciones: respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_lectura")):
        fallas.append("Revisá ej2_letra_lectura: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 30):
        fallas.append("Revisá ej2_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de la práctica de cobertura y amplitud."""
    nombres = ["ej3_ic90_media_li", "ej3_ic90_media_ls",
               "ej3_margen_media_90", "ej3_ee_media_n160",
               "ej3_margen_media_n160", "ej3_ic95_media_n160_li",
               "ej3_ic95_media_n160_ls", "ej3_ic90_prop_li",
               "ej3_ic90_prop_ls", "ej3_margen_prop_90",
               "ej3_ee_prop_n160", "ej3_margen_prop_n160",
               "ej3_ic95_prop_n160_li", "ej3_ic95_prop_n160_ls",
               "ej3_letra_cobertura", "ej3_letra_amplitud",
               "ej3_parrafo_cobertura"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_margen_media_90", "ej3_ee_media_n160",
              "ej3_margen_media_n160", "ej3_margen_prop_90",
              "ej3_ee_prop_n160", "ej3_margen_prop_n160"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for li, ls in [("ej3_ic90_media_li", "ej3_ic90_media_ls"),
                   ("ej3_ic95_media_n160_li", "ej3_ic95_media_n160_ls"),
                   ("ej3_ic90_prop_li", "ej3_ic90_prop_ls"),
                   ("ej3_ic95_prop_n160_li", "ej3_ic95_prop_n160_ls")]:
        xl = _numero(ns.get(li))
        xu = _numero(ns.get(ls))
        if xl is None or xu is None:
            fallas.append("Revisá " + li + " y " + ls + ": usá números.")
        elif not xl < xu:
            fallas.append("Revisá " + li + " y " + ls + ": el inferior "
                          "debe ser menor que el superior.")
    if not _opcion_valida(ns.get("ej3_letra_cobertura")):
        fallas.append("Revisá ej3_letra_cobertura: elegí A, B, C o D.")
    if not _opcion_valida(ns.get("ej3_letra_amplitud")):
        fallas.append("Revisá ej3_letra_amplitud: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_parrafo_cobertura"), 40):
        fallas.append("Revisá ej3_parrafo_cobertura: escribí al menos "
                      "40 caracteres sobre cobertura.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de la evaluación de la nota de la Dirección."""
    nombres = ["ej4_letra_eval", "ej4_reescritura", "ej4_sirve",
               "ej4_probabilidad_mu", "ej4_es_test", "ej4_limite"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_eval")):
        fallas.append("Revisá ej4_letra_eval: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej4_reescritura"), 40):
        fallas.append("Revisá ej4_reescritura: escribí una reescritura de "
                      "al menos 40 caracteres.")
    for k in ["ej4_sirve", "ej4_probabilidad_mu", "ej4_es_test"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _texto_ok(ns.get("ej4_limite"), 30):
        fallas.append("Revisá ej4_limite: nombrá al menos un límite, con "
                      "30 caracteres o más.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
