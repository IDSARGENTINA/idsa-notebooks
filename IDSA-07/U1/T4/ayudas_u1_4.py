"""Ayudas del notebook IDSA-07 U1.4 · Correlación.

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


def _signo_valido(valor):
    t = _texto(valor).strip().strip(". ")
    return (t.startswith("positiv") or t.startswith("negativ")
            or t in ("+", "-", "−", "mas", "menos"))


def _unidad_formal(valor):
    if not isinstance(valor, str):
        return False
    t = valor.strip()
    return 2 <= len(t) <= 50 and "___" not in t


def _unidad_cov_ok(valor):
    t = _texto(valor).replace(" ", "").replace("·", "").replace("*", "")
    t = t.replace("×", "").replace("x", "").replace("-", "")
    if "/" in t or "por" in t:
        return False
    return (("hora" in t or t.startswith("h"))
            and ("asistent" in t or "persona" in t))


def _adimensional_ok(valor):
    t = _texto(valor).replace(" ", "").replace("(", "").replace(")", "")
    return ("adimensional" in t
            or t in {"sinunidad", "sinunidades", "notieneunidad",
                     "notieneunidades", "ninguna", "ningunaunidad", "1"})


def _justificacion_ok(valor, minimo=40):
    return _texto_ok(valor, minimo)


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
    """Ejercicio 1: formato de n, medias, productos, covarianza y lectura."""
    nombres = ["ej1_n", "ej1_media_horas", "ej1_media_asistentes",
               "ej1_suma_productos", "ej1_cov", "ej1_unidad",
               "ej1_signo", "ej1_letra_cov", "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _entero_positivo(ns.get("ej1_n")):
        fallas.append("Revisá ej1_n: usá un entero positivo.")
    for k in ["ej1_media_horas", "ej1_media_asistentes"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    if _numero(ns.get("ej1_suma_productos")) is None:
        fallas.append("Revisá ej1_suma_productos: usá un número.")
    if _numero(ns.get("ej1_cov")) is None:
        fallas.append("Revisá ej1_cov: usá un número.")
    if not _unidad_formal(ns.get("ej1_unidad")):
        fallas.append("Revisá ej1_unidad: escribí una unidad, no ___.")
    if not _signo_valido(ns.get("ej1_signo")):
        fallas.append("Revisá ej1_signo: escribí positivo o negativo.")
    if not _opcion_valida(ns.get("ej1_letra_cov")):
        fallas.append("Revisá ej1_letra_cov: elegí A, B, C o D.")
    if not _justificacion_ok(ns.get("ej1_justificacion"), 40):
        fallas.append("Revisá ej1_justificacion: escribí una justificación "
                      "de al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato de desvíos, r, unidad, booleanos y opción."""
    nombres = ["ej2_s_horas", "ej2_s_asistentes", "ej2_r", "ej2_unidad",
               "ej2_signo", "ej2_cambia_con_escala", "ej2_es_pendiente",
               "ej2_letra_lectura", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_s_horas", "ej2_s_asistentes"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    xr = _numero(ns.get("ej2_r"))
    if xr is None or not (-1 <= xr <= 1):
        fallas.append("Revisá ej2_r: usá un número entre −1 y 1.")
    if not _unidad_formal(ns.get("ej2_unidad")):
        fallas.append("Revisá ej2_unidad: escribí una unidad o "
                      "«adimensional».")
    if not _signo_valido(ns.get("ej2_signo")):
        fallas.append("Revisá ej2_signo: escribí positivo o negativo.")
    for k in ["ej2_cambia_con_escala", "ej2_es_pendiente"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_lectura")):
        fallas.append("Revisá ej2_letra_lectura: elegí A, B, C o D.")
    if not _justificacion_ok(ns.get("ej2_justificacion"), 40):
        fallas.append("Revisá ej2_justificacion: escribí una justificación "
                      "de al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de n, r, forma, booleanos y justificación."""
    nombres = ["ej3_n", "ej3_r", "ej3_forma",
               "ej3_r_alto_es_buen_resumen", "ej3_cero_es_independencia",
               "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _entero_positivo(ns.get("ej3_n")):
        fallas.append("Revisá ej3_n: usá un entero positivo.")
    xr = _numero(ns.get("ej3_r"))
    if xr is None or not (-1 <= xr <= 1):
        fallas.append("Revisá ej3_r: usá un número entre −1 y 1.")
    if not _opcion_valida(ns.get("ej3_forma")):
        fallas.append("Revisá ej3_forma: elegí A, B, C o D.")
    for k in ["ej3_r_alto_es_buen_resumen", "ej3_cero_es_independencia"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _justificacion_ok(ns.get("ej3_justificacion"), 40):
        fallas.append("Revisá ej3_justificacion: escribí una justificación "
                      "de al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de la decisión, límites, cuentas y reporte."""
    nombres = ["ej4_letra_afirmacion", "ej4_causal",
               "ej4_confusor_posible", "ej4_sin_s10_n",
               "ej4_sin_s10_cov", "ej4_sin_s10_r",
               "ej4_signo_sin_s10", "ej4_centrales_n", "ej4_centrales_r",
               "ej4_horario_r", "ej4_reporte"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej4_letra_afirmacion")):
        fallas.append("Revisá ej4_letra_afirmacion: elegí A, B, C o D.")
    if _como_bool(ns.get("ej4_causal")) is None:
        fallas.append("Revisá ej4_causal: respondé True o False.")
    if not _texto_ok(ns.get("ej4_confusor_posible"), 5, 300):
        fallas.append("Revisá ej4_confusor_posible: nombrá una variable.")
    if not _entero_positivo(ns.get("ej4_sin_s10_n")):
        fallas.append("Revisá ej4_sin_s10_n: usá un entero positivo.")
    if _numero(ns.get("ej4_sin_s10_cov")) is None:
        fallas.append("Revisá ej4_sin_s10_cov: usá un número.")
    xr = _numero(ns.get("ej4_sin_s10_r"))
    if xr is None or not (-1 <= xr <= 1):
        fallas.append("Revisá ej4_sin_s10_r: usá un número entre −1 y 1.")
    if not _signo_valido(ns.get("ej4_signo_sin_s10")):
        fallas.append("Revisá ej4_signo_sin_s10: escribí positivo o "
                      "negativo.")
    if not _entero_positivo(ns.get("ej4_centrales_n")):
        fallas.append("Revisá ej4_centrales_n: usá un entero positivo.")
    xc = _numero(ns.get("ej4_centrales_r"))
    if xc is None or not (-1 <= xc <= 1):
        fallas.append("Revisá ej4_centrales_r: usá un número entre −1 y 1.")
    xh = _numero(ns.get("ej4_horario_r"))
    if xh is None or not (-1 <= xh <= 1):
        fallas.append("Revisá ej4_horario_r: usá un número entre −1 y 1.")
    if not _texto_ok(ns.get("ej4_reporte"), 30, 4000):
        fallas.append("Revisá ej4_reporte: escribí una frase de al menos "
                      "30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
