"""Ayudas del notebook IDSA-07 U2.4 · Bootstrap.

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


def _intervalo_ok(ns, li, ls):
    ll = _numero(ns.get(li))
    ul = _numero(ns.get(ls))
    if ll is None or ul is None:
        return False, "Revisá " + li + " y " + ls + ": usá números."
    if not ll < ul:
        return False, ("Revisá " + li + " y " + ls + ": el inferior debe "
                       "ser menor que el superior.")
    return True, ""


def verificar_ej1(ns):
    """Ejercicio 1: una réplica bootstrap (algoritmo, reemplazo, n y B)."""
    nombres = ["ej1_n", "ej1_B", "ej1_semilla", "ej1_distintos",
               "ej1_omitido", "ej1_media", "ej1_mediana", "ej1_prop",
               "ej1_letra_bn", "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for k in ["ej1_n", "ej1_B", "ej1_semilla", "ej1_distintos"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    x = _numero(ns.get("ej1_omitido"))
    if x is None or x < 0:
        fallas.append("Revisá ej1_omitido: usá un número no negativo.")
    for k in ["ej1_media", "ej1_mediana"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    xp = _numero(ns.get("ej1_prop"))
    if xp is None or not (0 < xp < 1):
        fallas.append("Revisá ej1_prop: usá una proporción entre 0 y 1.")
    if not _opcion_valida(ns.get("ej1_letra_bn")):
        fallas.append("Revisá ej1_letra_bn: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej1_justificacion"), 30):
        fallas.append("Revisá ej1_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: bootstrap de media y mediana con B=5000 y B=500."""
    nombres = ["ej2_B", "ej2_semilla", "ej2_media_media", "ej2_media_ee",
               "ej2_media_li", "ej2_media_ls", "ej2_mediana_media",
               "ej2_mediana_ee", "ej2_mediana_li", "ej2_mediana_ls",
               "ej2_B500_media_ee", "ej2_B500_media_li",
               "ej2_B500_media_ls", "ej2_B500_mediana_ee",
               "ej2_B500_mediana_li", "ej2_B500_mediana_ls",
               "ej2_letra_compara", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_B", "ej2_semilla"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej2_media_media", "ej2_media_ee", "ej2_mediana_media",
              "ej2_mediana_ee", "ej2_B500_media_ee",
              "ej2_B500_mediana_ee"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for li, ls in [("ej2_media_li", "ej2_media_ls"),
                   ("ej2_mediana_li", "ej2_mediana_ls"),
                   ("ej2_B500_media_li", "ej2_B500_media_ls"),
                   ("ej2_B500_mediana_li", "ej2_B500_mediana_ls")]:
        ok, msg = _intervalo_ok(ns, li, ls)
        if not ok:
            fallas.append(msg)
    if not _opcion_valida(ns.get("ej2_letra_compara")):
        fallas.append("Revisá ej2_letra_compara: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 30):
        fallas.append("Revisá ej2_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: bootstrap de la proporción y comparación con Wald."""
    nombres = ["ej3_B", "ej3_semilla", "ej3_phat", "ej3_media_media",
               "ej3_ee", "ej3_li", "ej3_ls", "ej3_wald_li",
               "ej3_wald_ls", "ej3_letra_compara",
               "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_B", "ej3_semilla"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej3_phat", "ej3_media_media", "ej3_ee"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
        elif x >= 1:
            fallas.append("Revisá " + k + ": es una proporción menor que 1.")
    for li, ls in [("ej3_li", "ej3_ls"),
                   ("ej3_wald_li", "ej3_wald_ls")]:
        ok, msg = _intervalo_ok(ns, li, ls)
        if not ok:
            fallas.append(msg)
            continue
        for k in [li, ls]:
            x = _numero(ns.get(k))
            if x is None or not (0 <= x <= 1):
                fallas.append("Revisá " + k + ": es un límite de proporción "
                              "entre 0 y 1.")
    if not _opcion_valida(ns.get("ej3_letra_compara")):
        fallas.append("Revisá ej3_letra_compara: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_justificacion"), 30):
        fallas.append("Revisá ej3_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: evaluar la afirmación sobre el bootstrap."""
    nombres = ["ej4_letra_eval", "ej4_arregla_sesgo", "ej4_es_exacto",
               "ej4_requiere_independencia", "ej4_errores",
               "ej4_uso_valido"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_eval")):
        fallas.append("Revisá ej4_letra_eval: elegí A, B, C o D.")
    for k in ["ej4_arregla_sesgo", "ej4_es_exacto",
              "ej4_requiere_independencia"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _texto_ok(ns.get("ej4_errores"), 40):
        fallas.append("Revisá ej4_errores: explicá los dos errores, con "
                      "al menos 40 caracteres.")
    if not _texto_ok(ns.get("ej4_uso_valido"), 30):
        fallas.append("Revisá ej4_uso_valido: proponé un uso válido, con "
                      "al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
