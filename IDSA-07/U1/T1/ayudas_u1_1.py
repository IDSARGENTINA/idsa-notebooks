"""Ayudas del notebook IDSA-07 U1.1 · Tipos de variables y resúmenes.

Validación formal: presencia, tipo, estructura, longitudes y coherencia
básica (por ejemplo, denominador = n−1). No contiene respuestas ni valores
esperados: la corrección de las respuestas vive en el validador privado de
build, fuera del repo público.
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


def _texto_ok(valor, minimo=30):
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


def _vector_numerico(valor, largo, entero=False):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    if len(v) != largo:
        return False
    for x in v:
        z = _numero(x)
        if z is None or (entero and not z.is_integer()):
            return False
    return True


def _vector_en_rango(valor, largo, minimo, maximo, entero=False):
    if not _vector_numerico(valor, largo, entero=entero):
        return False
    return all(minimo <= float(x) <= maximo for x in valor)



def _nivel_ordinal(valor, minimo=1, maximo=5):
    x = _numero(valor)
    return (x is not None and x.is_integer()
            and minimo <= x <= maximo)


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _clasificacion_conocida(valor):
    t = _texto(valor).replace("_", " ").replace("-", " ")
    t = " ".join(t.split())
    validos = {
        "identificador", "identificador nominal", "id",
        "nominal", "categorica nominal", "cualitativa nominal",
        "ordinal", "categorica ordinal", "cualitativa ordinal",
        "discreta", "cuantitativa discreta",
        "continua", "cuantitativa continua",
        "binaria nominal", "nominal binaria", "binaria",
    }
    return t in validos


def _unidad_formal(valor):
    if not isinstance(valor, str):
        return False
    t = valor.strip()
    return 2 <= len(t) <= 40 and "___" not in t


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: formato de clasificaciones, unidades, booleanos y letra."""
    cols = ["ej1_col_sucursal", "ej1_col_tipo", "ej1_col_tamano",
            "ej1_col_visitas_mes", "ej1_col_prestamos_mes",
            "ej1_col_satisfaccion", "ej1_col_espera_min",
            "ej1_col_tiene_sala"]
    units = ["ej1_unidad_visitas_mes", "ej1_unidad_prestamos_mes",
             "ej1_unidad_espera_min"]
    bools = ["ej1_sucursal_se_promedia",
             "ej1_satisfaccion_admite_media", "ej1_visitas_escala_razon",
             "ej1_espera_escala_razon"]
    if not _pedir_celda(ns, cols + units + bools + ["ej1_letra_rol"], "1"):
        return
    fallas = []
    for k in cols:
        if not _clasificacion_conocida(ns.get(k)):
            fallas.append("Revisá " + k + ": usá uno de los códigos de "
                          "tipo/escala indicados.")
    for k in units:
        if not _unidad_formal(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí una unidad, no ___.")
    for k in bools:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej1_letra_rol")):
        fallas.append("Revisá ej1_letra_rol: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: estructura de frecuencias, porcentajes y ordinales."""
    nombres = ["ej2_tipo_frec", "ej2_tipo_pct", "ej2_satisfaccion_frec",
        "ej2_satisfaccion_pct", "ej2_moda_satisfaccion",
        "ej2_mediana_satisfaccion", "ej2_mediana_tamano",
        "ej2_tipo_tiene_empate", "ej2_media_satisfaccion_permitida",
        "ej2_letra_ordinal", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _vector_en_rango(ns.get("ej2_tipo_frec"), 3, 0, 10**9, True):
        fallas.append("Revisá ej2_tipo_frec: lista de tres frecuencias "
                      "enteras no negativas.")
    if not _vector_en_rango(ns.get("ej2_tipo_pct"), 3, 0, 100):
        fallas.append("Revisá ej2_tipo_pct: lista de tres porcentajes "
                      "entre 0 y 100.")
    if not _vector_en_rango(ns.get("ej2_satisfaccion_frec"), 4, 0, 10**9, True):
        fallas.append("Revisá ej2_satisfaccion_frec: lista de cuatro "
                      "frecuencias enteras no negativas.")
    if not _vector_en_rango(ns.get("ej2_satisfaccion_pct"), 4, 0, 100):
        fallas.append("Revisá ej2_satisfaccion_pct: lista de cuatro "
                      "porcentajes entre 0 y 100.")
    if not _nivel_ordinal(ns.get("ej2_moda_satisfaccion")):
        fallas.append("Revisá ej2_moda_satisfaccion: usá un nivel entero "
                      "entre 1 y 5.")
    if not _nivel_ordinal(ns.get("ej2_mediana_satisfaccion")):
        fallas.append("Revisá ej2_mediana_satisfaccion: nivel entero "
                      "entre 1 y 5.")
    etiquetas = ("chica", "mediana", "grande")
    if _texto(ns.get("ej2_mediana_tamano")) not in etiquetas:
        fallas.append("Revisá ej2_mediana_tamano: usá una de las "
                      "categorías de tamano.")
    for k in ["ej2_tipo_tiene_empate", "ej2_media_satisfaccion_permitida"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_ordinal")):
        fallas.append("Revisá ej2_letra_ordinal: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 40):
        fallas.append("Revisá ej2_justificacion: escribí una justificación "
                      "de al menos 40 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de resúmenes y coherencia denominador=n−1."""
    nombres = ["ej3_n", "ej3_denominador_s", "ej3_visitas_resumen",
        "ej3_espera_resumen", "ej3_unidad_s_visitas",
        "ej3_unidad_s_espera", "ej3_media_espera_mayor",
        "ej3_letra_dispersion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _entero_positivo(ns.get("ej3_n")):
        fallas.append("Revisá ej3_n: usá un entero positivo.")
    if not _entero_positivo(ns.get("ej3_denominador_s")):
        fallas.append("Revisá ej3_denominador_s: usá un entero positivo.")
    nval = _numero(ns.get("ej3_n"))
    dval = _numero(ns.get("ej3_denominador_s"))
    if nval is not None and dval is not None and dval != nval - 1:
        fallas.append("Revisá ej3_denominador_s: para s debe ser n−1 "
                      "según tu n.")
    for k in ["ej3_visitas_resumen", "ej3_espera_resumen"]:
        if not _vector_numerico(ns.get(k), 4):
            fallas.append("Revisá " + k + ": lista de cuatro números "
                          "[media, mediana, s, rango].")
        elif float(ns[k][2]) < 0 or float(ns[k][3]) < 0:
            fallas.append("Revisá " + k + ": s y rango no pueden ser "
                          "negativos.")
    for k in ["ej3_unidad_s_visitas", "ej3_unidad_s_espera"]:
        if not _unidad_formal(ns.get(k)):
            fallas.append("Revisá " + k + ": escribí una unidad.")
    if _como_bool(ns.get("ej3_media_espera_mayor")) is None:
        fallas.append("Revisá ej3_media_espera_mayor: respondé True o False.")
    if not _opcion_valida(ns.get("ej3_letra_dispersion")):
        fallas.append("Revisá ej3_letra_dispersion: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato y longitudes; sin veredictos esperados."""
    nombres = ["ej4_sostiene_1", "ej4_sostiene_2",
        "ej4_reescritura_satisfaccion", "ej4_mediana_satisfaccion_caso",
        "ej4_moda_satisfaccion_caso", "ej4_rango_robusto", "ej4_s_robusta",
        "ej4_media_robusta", "ej4_mediana_robusta",
        "ej4_45_atipico_confirmado", "ej4_comparar_s_entre_variables",
        "ej4_generalizar_a_todas", "ej4_letra_robustez",
        "ej4_letra_alcance", "ej4_n", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_sostiene_1", "ej4_sostiene_2", "ej4_rango_robusto",
        "ej4_s_robusta", "ej4_media_robusta", "ej4_mediana_robusta",
        "ej4_45_atipico_confirmado", "ej4_comparar_s_entre_variables",
        "ej4_generalizar_a_todas"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_mediana_satisfaccion_caso",
              "ej4_moda_satisfaccion_caso"]:
        if not _nivel_ordinal(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un nivel entero entre 1 y 5.")
    if not _entero_positivo(ns.get("ej4_n")):
        fallas.append("Revisá ej4_n: usá un entero positivo.")
    if not _texto_ok(ns.get("ej4_reescritura_satisfaccion"), 40):
        fallas.append("Revisá ej4_reescritura_satisfaccion: escribí una "
                      "reescritura de al menos 40 caracteres.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 60):
        fallas.append("Revisá ej4_explicacion_final: escribí una nota de "
                      "al menos 60 caracteres.")
    for k in ["ej4_letra_robustez", "ej4_letra_alcance"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
