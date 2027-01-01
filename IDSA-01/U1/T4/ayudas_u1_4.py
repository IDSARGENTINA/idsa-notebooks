"""Ayudas del notebook U1.4 · Funciones de uso frecuente (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las explicaciones escritas no se evalúan automáticamente: la verificación
comprueba familias, conjuntos, números, decisiones y letras; los textos libres
se revisan con los criterios de la solución.
"""
from __future__ import annotations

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


def _numero_igual(valor, esperado):
    """Compara un número (o un texto con un número) con tolerancia."""
    if isinstance(valor, bool):
        return False
    if not isinstance(valor, str):
        try:
            return abs(float(valor) - esperado) < 1e-9
        except (TypeError, ValueError):
            return False
    t = _texto(valor).replace("−", "-").replace("–", "-")
    m = re.search(r"[-+]?\d[\d.,]*", t)
    if not m:
        return False
    s = m.group(0)
    candidatos = {s, s.replace(".", "").replace(",", "."),
                  s.replace(".", ""), s.replace(",", ".")}
    for cand in candidatos:
        try:
            if abs(float(cand) - esperado) < 1e-9:
                return True
        except ValueError:
            continue
    return False


def _numero_cerca(valor, esperado, tolerancia):
    """Compara un número (o texto con un número) con una tolerancia elegida."""
    if isinstance(valor, bool):
        return False
    if not isinstance(valor, str):
        try:
            return abs(float(valor) - esperado) <= tolerancia
        except (TypeError, ValueError):
            return False
    t = _texto(valor).replace("−", "-").replace("–", "-")
    m = re.search(r"[-+]?\d[\d.,]*", t)
    if not m:
        return False
    s = m.group(0)
    candidatos = {s, s.replace(".", "").replace(",", "."),
                  s.replace(".", ""), s.replace(",", ".")}
    for cand in candidatos:
        try:
            if abs(float(cand) - esperado) <= tolerancia:
                return True
        except ValueError:
            continue
    return False


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor)
    if texto in ("true", "verdadero", "si", "1"):
        return True
    if texto in ("false", "falso", "no", "0"):
        return False
    return None


def _familia_ok(valor, esperada):
    """Acepta el nombre de la familia (con o sin la palabra «función»)."""
    t = _texto(valor)
    t = t.replace("(", " ").replace(")", " ").replace("-", " ")
    t = re.sub(r"\b(funcion|familia|modelo)\b", " ", t)
    t = re.sub(r"[^a-z ]", " ", t)
    t = " ".join(t.split())
    variantes = {
        "lineal": {"lineal", "linear"},
        "cuadratica": {"cuadratica", "parabola", "parabolica"},
        "exponencial": {"exponencial"},
        "logaritmica": {"logaritmica", "logaritmo", "log"},
        "logistica": {"logistica", "sigmoide", "logistica sigmoide",
                      "sigmoide logistica"},
    }
    return t in variantes[esperada]


def _conjunto_ok(valor, esperado):
    """Compara dominio/imagen con notación de conjuntos sencilla."""
    t = _texto(valor).strip().strip(".")
    t = t.replace("−", "-").replace("–", "-").replace(" ", "")
    t = t.replace("infinito", "∞").replace("inf", "∞")
    t = t.replace("ℝ", "r")
    t = t.replace("+∞", "∞")
    t = t.strip("{}")
    if esperado == "R":
        return t in {"r", "reales", "todoslosreales", "(-∞,∞)"}
    if esperado == "(0,∞)" and t in {"0<y<∞", "0<x<∞"}:
        return True
    return t == esperado


def _signo_positivo(valor):
    """Reconoce una respuesta positiva; atiende negaciones y símbolos."""
    t = _texto(valor).strip().replace("−", "-")
    if t in ("+", "positivo", "positiva"):
        return True
    if t in ("-", "negativo", "negativa"):
        return False
    if re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", t):
        return float(t.replace(",", ".")) > 0
    t = re.sub(r"\b(?:no|ni)(?:\s+es)?\s+negativ[oa]s?\b", " ", t)
    if re.search(r"\bnegativ[oa]s?\b", t) or re.search(r"\bcero\b", t):
        return False
    for m in re.finditer(r"\bpositiv[oa]s?\b", t):
        previo = t[max(0, m.start() - 24):m.start()]
        if re.search(r"\b(?:no|ni|nunca)\s*,?\s*(?:(?:es|son)\s*,?\s*)?$",
                     previo):
            continue
        return True
    return False


def _frase_limpia(texto):
    limpio = re.sub(r"[^a-z ]", " ", _texto(texto))
    return re.sub(r"\s+", " ", limpio).strip()


OPCIONES_EJ2 = {
    "A": "Ambas crecen y son cóncavas hacia arriba, pero f crece más que g en el tramo entre x=3 y x=4.",
    "B": "Ambas crecen y son cóncavas hacia arriba; g crece más entre 3 y 4, aunque en tramos cortos se parecen.",
    "C": "f es cóncava hacia arriba y g es cóncava hacia abajo: por eso sus tasas promedio tienen signos distintos.",
    "D": "Son la misma función porque coinciden en x=2 y en x=4; con esos dos puntos alcanza para decidir.",
}

OPCIONES_EJ3 = {
    "A": "L es el techo; k es una escala de rapidez; x0 es el punto medio; a es el valor inicial.",
    "B": "L es el valor inicial; k es el punto medio; x0 es la base; a es el valor máximo.",
    "C": "L es el techo; k es el punto medio; x0 es el valor inicial; a es la razón multiplicativa.",
    "D": "L es el máximo que se alcanza; k es el punto medio; x0 es la escala; a es la base.",
}

_OPCIONES_NORM = {
    "EJ2": {k: _frase_limpia(v) for k, v in OPCIONES_EJ2.items()},
    "EJ3": {k: _frase_limpia(v) for k, v in OPCIONES_EJ3.items()},
}


def _letra_elegida(valor, opciones_norm):
    """Devuelve la letra A-D elegida, o None."""
    t = _texto(valor).strip()
    t = t.replace("*", "").replace("`", "").strip()
    t = t.replace("opcion", "").strip()
    compacto = re.sub(r"\s+", "", t)
    m = re.fullmatch(r"[\(\[]?([abcd])[\)\]\.]?", compacto)
    if m:
        return m.group(1).upper()
    m = re.match(r"^[\(\[]?([abcd])[\)\]\.:\-]\s*(.+)$", t, flags=re.S)
    if m:
        resto = _frase_limpia(m.group(2))
        if resto == opciones_norm[m.group(1).upper()]:
            return m.group(1).upper()
        for otra, frase in opciones_norm.items():
            if resto == frase:
                return otra
    limpia = _frase_limpia(t)
    for letra, frase in opciones_norm.items():
        if limpia == frase:
            return letra
    return None


def _letra_ok(valor, esperada, opciones_norm):
    return _letra_elegida(valor, opciones_norm) == esperada


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


FAMILIAS = {"S1": "cuadratica", "S2": "logistica", "S3": "lineal",
            "S4": "exponencial", "S5": "logaritmica"}
DOMINIOS = {"S1": "R", "S2": "R", "S3": "R", "S4": "R", "S5": "(0,∞)"}
IMAGENES = {"S1": "[10,∞)", "S2": "(0,120)", "S3": "R", "S4": "(0,∞)",
            "S5": "R"}


def verificar_ej1(ns):
    """Ejercicio 1: familia, dominio e imagen de las cinco series S1..S5."""
    nombres = []
    for i in range(1, 6):
        nombres += ["familia_S" + str(i), "dominio_S" + str(i),
                    "imagen_S" + str(i), "justificacion_S" + str(i)]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for i in range(1, 6):
        k = "S" + str(i)
        if not _familia_ok(ns.get("familia_" + k), FAMILIAS[k]):
            fallas.append(
                "Revisá familia_" + k + ": mirá el patrón de cambios, el "
                "signo y la concavidad de esa serie en su tramo."
            )
        if not _conjunto_ok(ns.get("dominio_" + k), DOMINIOS[k]):
            fallas.append(
                "Revisá dominio_" + k + ": se pide el dominio natural de la "
                "familia; usá R o la notación de intervalo con ∞."
            )
        if not _conjunto_ok(ns.get("imagen_" + k), IMAGENES[k]):
            fallas.append(
                "Revisá imagen_" + k + ": se pide la imagen natural de la "
                "familia; usá R o la notación de intervalo con ∞."
            )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las cinco familias, sus dominios y sus "
            "imágenes. Las justificaciones escritas (justificacion_S1 a "
            "justificacion_S5) no se corrigen acá: revisalas con los "
            "criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: f(x)=x² y g(x)=2^x en [0,4]."""
    nombres = ["f_3", "g_3", "f_4", "g_4", "tasa_f_3_4", "tasa_g_3_4",
               "concava_f", "concava_g", "coinciden_implica_iguales",
               "letra_comparacion", "cuando_se_parecen"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("f_3", 9.0, "f(3)=3²"),
        ("g_3", 8.0, "g(3)=2³"),
        ("f_4", 16.0, "f(4)=4²"),
        ("g_4", 16.0, "g(4)=2⁴"),
    ]:
        if not _numero_igual(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    if not _numero_igual(ns.get("tasa_f_3_4"), 7.0):
        fallas.append(
            "Revisá tasa_f_3_4: es (f(4)−f(3))/(4−3)."
        )
    if not _numero_igual(ns.get("tasa_g_3_4"), 8.0):
        fallas.append(
            "Revisá tasa_g_3_4: es (g(4)−g(3))/(4−3)."
        )
    if _como_bool(ns.get("concava_f")) is not True:
        fallas.append(
            "Revisá concava_f: las secantes de x² tienen pendiente que "
            "aumenta cuando x crece."
        )
    if _como_bool(ns.get("concava_g")) is not True:
        fallas.append(
            "Revisá concava_g: las secantes de 2^x tienen pendiente que "
            "aumenta cuando x crece."
        )
    if _como_bool(ns.get("coinciden_implica_iguales")) is not False:
        fallas.append(
            "Revisá coinciden_implica_iguales: coincidir en dos puntos "
            "no convierte a dos funciones distintas en la misma."
        )
    if not _letra_ok(ns.get("letra_comparacion"), "B",
                     _OPCIONES_NORM["EJ2"]):
        fallas.append(
            "Revisá letra_comparacion: compará las tasas de [3,4] (7 y 8) "
            "y mirá que ambas son cóncavas hacia arriba."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: los valores, las tasas, la concavidad "
            "y la comparación. La explicación escrita (cuando_se_parecen) "
            "no se corrige acá: revisala con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: logística normalizada, logaritmo y parámetros."""
    nombres = ["dominio_logistica", "imagen_logistica",
               "asintota_logistica_inferior", "asintota_logistica_superior",
               "dominio_log", "imagen_log", "asintota_log",
               "L_valor", "k_valor", "x0_valor", "mitad_valor", "a_valor",
               "letra_parametros", "interpretacion_parametros"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado in [
        ("dominio_logistica", "R"), ("imagen_logistica", "(0,150)"),
        ("dominio_log", "(0,∞)"), ("imagen_log", "R"),
    ]:
        if not _conjunto_ok(ns.get(nombre), esperado):
            fallas.append(
                "Revisá " + nombre + ": usá R o un intervalo con ∞, sin texto."
            )
    for nombre, esperado, pista in [
        ("asintota_logistica_inferior", 0.0, "y=0"),
        ("asintota_logistica_superior", 150.0, "y=L=150"),
        ("asintota_log", 0.0, "x=0"),
        ("L_valor", 150.0, "techo de la logística"),
        ("x0_valor", 3.0, "punto medio, en años"),
        ("mitad_valor", 75.0, "L/2, en socios"),
        ("a_valor", 7.0, "M(0), en miles de unidades"),
    ]:
        if not _numero_igual(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": mirá " + pista + ".")
    k_texto = _texto(ns.get("k_valor")).replace(" ", "")
    k_ok = ("ln" in k_texto and "3" in k_texto) or _numero_cerca(
        ns.get("k_valor"), 1.098612, 0.001
    )
    if not k_ok:
        fallas.append(
            "Revisá k_valor: es ln(3)≈1,099 por año; podés escribirlo "
            "como ln(3) o con tres decimales."
        )
    if not _letra_ok(ns.get("letra_parametros"), "A",
                     _OPCIONES_NORM["EJ3"]):
        fallas.append(
            "Revisá letra_parametros: L es techo, k es escala, x0 es el "
            "punto medio y a es el valor inicial M(0)."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: dominios, imágenes, asíntotas, valores "
            "y letra. La interpretación escrita (interpretacion_parametros) "
            "no se corrige acá: revisala con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): síntesis y transferencia del vivero."""
    nombres = ["familia_transferencia", "dominio_transferencia",
               "imagen_transferencia", "asintota_transferencia",
               "a_transferencia", "b_transferencia",
               "signo_tasa_transferencia", "justificacion_transferencia",
               "limite_transferencia", "recomendacion_final", "limite_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _familia_ok(ns.get("familia_transferencia"), "exponencial"):
        fallas.append(
            "Revisá familia_transferencia: mirá si el cociente entre valores "
            "consecutivos se mantiene y si los incrementos cambian."
        )
    if not _conjunto_ok(ns.get("dominio_transferencia"), "R"):
        fallas.append("Revisá dominio_transferencia: usá R o (-∞,∞).")
    if not _conjunto_ok(ns.get("imagen_transferencia"), "(0,∞)"):
        fallas.append(
            "Revisá imagen_transferencia: la exponencial tiene imagen (0,∞)."
        )
    if not _numero_igual(ns.get("asintota_transferencia"), 0.0):
        fallas.append(
            "Revisá asintota_transferencia: escribí 0 para la asíntota y=0."
        )
    if not _numero_igual(ns.get("a_transferencia"), 80.0):
        fallas.append(
            "Revisá a_transferencia: en y=a·b^x, a es el valor en x=0."
        )
    if not _numero_igual(ns.get("b_transferencia"), 1.5):
        fallas.append(
            "Revisá b_transferencia: es el cociente entre dos valores "
            "consecutivos de la transferencia."
        )
    if not _signo_positivo(ns.get("signo_tasa_transferencia")):
        fallas.append(
            "Revisá signo_tasa_transferencia: la serie crece, así que la "
            "tasa tiene signo positivo."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: la familia, dominio, imagen, "
            "asíntota, a, b y el signo de la transferencia. Los textos "
            "escritos (justificacion_transferencia, limite_transferencia, "
            "recomendacion_final, limite_final) no se corrigen acá: "
            "revisalos con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))
