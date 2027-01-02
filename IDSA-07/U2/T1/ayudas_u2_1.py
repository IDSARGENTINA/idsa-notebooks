"""Ayudas del notebook IDSA-07 U2.1 · Población, muestra y sesgos.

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


def _numero_en_rango(valor, minimo, maximo):
    x = _numero(valor)
    return x is not None and minimo <= x <= maximo


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _etiqueta_normalizada(valor):
    t = _texto(valor).replace("_", " ").replace("-", " ")
    return " ".join(t.split())


def _riesgo_conocido(valor):
    t = _etiqueta_normalizada(valor)
    return t in {
        "error de muestreo", "cobertura o ponderacion", "cobertura",
        "ponderacion", "sesgo de seleccion", "seleccion",
        "autoseleccion", "no respuesta", "sesgo de no respuesta",
    }


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: formato de conceptos, unidades, N/n, μ/p y x̄/p̂."""
    nombres = ["ej1_letra_conceptos", "ej1_corte_es",
        "ej1_escenario_b_es", "ej1_marco_es_lista", "ej1_unidad_sucursales",
        "ej1_unidad_usuarios", "ej1_N_sucursales", "ej1_n_srs",
        "ej1_mu_sucursales", "ej1_p_sala", "ej1_xbarra_srs",
        "ej1_phat_srs", "ej1_N_usuarios", "ej1_n_respuestas",
        "ej1_mu_usuarios", "ej1_xbarra_respondientes",
        "ej1_mu_es_parametro", "ej1_xbarra_es_estadistico"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _opcion_valida(ns.get("ej1_letra_conceptos")):
        fallas.append("Revisá ej1_letra_conceptos: elegí A, B, C o D.")
    for k in ["ej1_corte_es", "ej1_escenario_b_es"]:
        if _texto(ns.get(k)) not in ("poblacion", "muestra"):
            fallas.append("Revisá " + k + ": escribí poblacion o muestra.")
    for k in ["ej1_unidad_sucursales", "ej1_unidad_usuarios"]:
        if not _texto_ok(ns.get(k), 3):
            fallas.append("Revisá " + k + ": escribí la unidad de "
                          "observación.")
    for k in ["ej1_N_sucursales", "ej1_n_srs", "ej1_N_usuarios",
              "ej1_n_respuestas"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej1_mu_sucursales", "ej1_xbarra_srs",
              "ej1_mu_usuarios", "ej1_xbarra_respondientes"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    for k in ["ej1_p_sala", "ej1_phat_srs"]:
        if not _numero_en_rango(ns.get(k), 0, 1):
            fallas.append("Revisá " + k + ": usá una proporción entre 0 y 1.")
    for k in ["ej1_marco_es_lista", "ej1_mu_es_parametro",
              "ej1_xbarra_es_estadistico"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato de diseño y riesgo principal."""
    nombres = ["ej2_srs_prob", "ej2_estratificado_prob",
        "ej2_conveniencia_prob", "ej2_voluntario_prob",
        "ej2_srs_riesgo", "ej2_estratificado_riesgo",
        "ej2_conveniencia_riesgo", "ej2_voluntario_riesgo",
        "ej2_mas_n_corrige_sesgo", "ej2_estratificar_elimina_cobertura",
        "ej2_letra_diseno"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_srs_prob", "ej2_estratificado_prob",
              "ej2_conveniencia_prob", "ej2_voluntario_prob",
              "ej2_mas_n_corrige_sesgo",
              "ej2_estratificar_elimina_cobertura"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej2_srs_riesgo", "ej2_estratificado_riesgo",
              "ej2_conveniencia_riesgo", "ej2_voluntario_riesgo"]:
        if not _riesgo_conocido(ns.get(k)):
            fallas.append("Revisá " + k + ": usá uno de los códigos de "
                          "riesgo indicados.")
    if not _opcion_valida(ns.get("ej2_letra_diseno")):
        fallas.append("Revisá ej2_letra_diseno: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de medias, diferencias y cobertura de práctica."""
    nombres = ["ej3_N", "ej3_media_poblacional", "ej3_conveniencia_n",
        "ej3_conveniencia_media", "ej3_conveniencia_diferencia",
        "ej3_marco_n", "ej3_marco_cobertura", "ej3_marco_media",
        "ej3_marco_diferencia", "ej3_conveniencia_mecanismo",
        "ej3_marco_mecanismo", "ej3_letra_mecanismos"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_N", "ej3_conveniencia_n", "ej3_marco_n"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej3_media_poblacional", "ej3_conveniencia_media",
              "ej3_conveniencia_diferencia", "ej3_marco_media",
              "ej3_marco_diferencia"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if not _numero_en_rango(ns.get("ej3_marco_cobertura"), 0, 1):
        fallas.append("Revisá ej3_marco_cobertura: usá una proporción "
                      "entre 0 y 1.")
    for k in ["ej3_conveniencia_mecanismo", "ej3_marco_mecanismo"]:
        if not _riesgo_conocido(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un código de mecanismo.")
    if not _opcion_valida(ns.get("ej3_letra_mecanismos")):
        fallas.append("Revisá ej3_letra_mecanismos: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de la evaluación, propuesta y límites."""
    nombres = ["ej4_afirmacion_sostenible", "ej4_letra_alcance",
        "ej4_n_usuarios", "ej4_n_respuestas", "ej4_unidad_analisis",
        "ej4_media_poblacional_usuarios", "ej4_media_respondientes",
        "ej4_sesgo_autoseleccion", "ej4_sesgo_principal",
        "ej4_mas_n_corrige_sesgo", "ej4_letra_propuesta",
        "ej4_generaliza_a_sucursales", "ej4_reescritura_afirmacion",
        "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_afirmacion_sostenible", "ej4_mas_n_corrige_sesgo",
              "ej4_generaliza_a_sucursales"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_letra_alcance", "ej4_letra_propuesta"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    for k in ["ej4_n_usuarios", "ej4_n_respuestas"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    if not _texto_ok(ns.get("ej4_unidad_analisis"), 4):
        fallas.append("Revisá ej4_unidad_analisis: escribí la unidad.")
    for k in ["ej4_media_poblacional_usuarios",
              "ej4_media_respondientes", "ej4_sesgo_autoseleccion"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    if not _riesgo_conocido(ns.get("ej4_sesgo_principal")):
        fallas.append("Revisá ej4_sesgo_principal: usá un código de sesgo.")
    if not _texto_ok(ns.get("ej4_reescritura_afirmacion"), 40):
        fallas.append("Revisá ej4_reescritura_afirmacion: escribí una "
                      "reescritura de al menos 40 caracteres.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 60):
        fallas.append("Revisá ej4_explicacion_final: escribí una nota de "
                      "al menos 60 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
