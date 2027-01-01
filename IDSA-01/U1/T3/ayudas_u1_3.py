"""Ayudas del notebook U1.3 · Límite intuitivo y derivada (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las explicaciones escritas no se evalúan automáticamente: la verificación
comprueba números, unidades, decisiones y letras de razón; los textos libres
se revisan con los criterios de la solución.
"""
from __future__ import annotations

import ast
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
    """Compara un número (o un texto con un número) con tolerancia.

    Si es texto, prueba también lecturas con separador de miles: «1.900»
    puede ser 1900 o 1,9; se acepta si alguna coincide con lo esperado.
    """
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


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor)
    if texto in ("true", "verdadero", "si", "1"):
        return True
    if texto in ("false", "falso", "no", "0"):
        return False
    return None


def _signo_numerico(valor):
    """Devuelve 1, -1, 0 o None para valores como «+», «−5», «8» o «0»."""
    t = _texto(valor).strip().replace("−", "-")
    if t in ("+", "positivo", "positiva"):
        return 1
    if t in ("-", "negativo", "negativa"):
        return -1
    if t in ("cero",):
        return 0
    if re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", t):
        n = float(t.replace(",", "."))
        return (n > 0) - (n < 0)
    return None


def _signo_positivo(valor):
    """Reconoce una respuesta positiva y atiende la negación cercana."""
    n = _signo_numerico(valor)
    if n is not None:
        return n == 1
    t = _texto(valor)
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


def _signo_negativo(valor):
    """Reconoce una respuesta negativa y atiende la negación cercana."""
    n = _signo_numerico(valor)
    if n is not None:
        return n == -1
    t = _texto(valor)
    t = re.sub(r"\b(?:no|ni)(?:\s+es)?\s+positiv[oa]s?\b", " ", t)
    if re.search(r"\bpositiv[oa]s?\b", t) or re.search(r"\bcero\b", t):
        return False
    for m in re.finditer(r"\bnegativ[oa]s?\b", t):
        previo = t[max(0, m.start() - 24):m.start()]
        if re.search(r"\b(?:no|ni|nunca)\s*,?\s*(?:(?:es|son)\s*,?\s*)?$",
                     previo):
            continue
        return True
    return False


def _unidad_velocidad(valor):
    """True si el texto dice metros por segundo, en ese orden."""
    t = _texto(valor).strip().strip(".")
    t = t.replace("²", "2")
    t = t.split("(", 1)[0].strip()
    t = re.sub(r"\s+", " ", t)
    return re.fullmatch(
        r"(?:m|mts?|metros?)\s*(?:/|por)\s*(?:s|seg|segundos?)\b", t
    ) is not None


def _coef_lineal(nodo, variable):
    """Devuelve (pendiente, ordenada) de un AST lineal, o None."""
    if isinstance(nodo, ast.Expression):
        return _coef_lineal(nodo.body, variable)
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)) \
            and not isinstance(nodo.value, bool):
        return (0.0, float(nodo.value))
    if isinstance(nodo, ast.Name) and nodo.id == variable:
        return (1.0, 0.0)
    if isinstance(nodo, ast.UnaryOp):
        c = _coef_lineal(nodo.operand, variable)
        if c is None:
            return None
        if isinstance(nodo.op, ast.USub):
            return (-c[0], -c[1])
        if isinstance(nodo.op, ast.UAdd):
            return c
        return None
    if isinstance(nodo, ast.BinOp):
        a = _coef_lineal(nodo.left, variable)
        b = _coef_lineal(nodo.right, variable)
        if a is None or b is None:
            return None
        if isinstance(nodo.op, ast.Add):
            return (a[0] + b[0], a[1] + b[1])
        if isinstance(nodo.op, ast.Sub):
            return (a[0] - b[0], a[1] - b[1])
        if isinstance(nodo.op, ast.Mult):
            if a[0] == 0 and b[0] == 0:
                return (0.0, a[1] * b[1])
            if a[0] == 0:
                return (b[0] * a[1], b[1] * a[1])
            if b[0] == 0:
                return (a[0] * b[1], a[1] * b[1])
            return None
        if isinstance(nodo.op, ast.Div):
            if b[0] != 0 or abs(b[1]) < 1e-15:
                return None
            return (a[0] / b[1], a[1] / b[1])
        return None
    return None


def _expresion_lineal_ok(valor, variable, pendiente, ordenada):
    """Comprueba que la expresión sea lineal en la variable indicada.

    Acepta 8+2h, 2h+8, 8+2*h, 8+2h, h≠0 y 8+2h (h≠0); también
    12+12(t-2), 12(t-2)+12 y 12t-12. No alcanza con coincidir en tres
    puntos: se revisan los coeficientes del AST. Se rechaza una cuadrática
    o cúbica aunque coincida en algunos puntos.
    """
    crudo = str(valor).replace("≠", "!=")
    # Quitamos la aclaracion h!=0, con o sin parentesis.
    crudo = re.sub(r"\s*\([^()]*!=[^()]*\)", " ", crudo)
    t = _texto(crudo).replace("−", "-").replace("–", "-")
    if " para " in t:
        t = t.split(" para ", 1)[0]
    t = t.replace("·", "*").replace("×", "*").replace(" ", "")
    t = re.sub(r"\b" + re.escape(variable) + r"!=0\b", "", t)
    t = re.sub(r"\(\s*\)", "", t).strip(",;")
    if "!" in t:
        return False
    if "=" in t:
        t = t.rsplit("=", 1)[1]
    t = t.rstrip(".")
    if not t or "**" in t:
        return False
    v = re.escape(variable)
    # Multiplicacion implicita: 2h, 2 h y 12(t-2).
    t = re.sub(r"(\d)(?=" + v + r")", r"\1*", t)
    t = re.sub(r"(\d)(?=\()", r"\1*", t)
    if not re.fullmatch(r"[0-9" + v + r"+\-*/().]+", t):
        return False
    try:
        arbol = ast.parse(t, mode="eval")
    except SyntaxError:
        return False
    c = _coef_lineal(arbol, variable)
    if c is None:
        return False
    return abs(c[0] - pendiente) < 1e-9 and abs(c[1] - ordenada) < 1e-9


def _tipo_recta_ok(valor, esperado):
    t = _texto(valor).strip(" .")
    return t in (esperado, "recta " + esperado,
                 "la recta " + esperado)


def _frase_limpia(texto):
    """Solo letras minúsculas y espacios: sin acentos ni puntuación."""
    limpio = re.sub(r"[^a-z ]", " ", _texto(texto))
    return re.sub(r"\s+", " ", limpio).strip()


OPCIONES_EJ2 = {
    "A": "La función tiene un salto en x = 1: los dos tramos no se tocan en la esquina.",
    "B": "La pendiente vale 0 porque la gráfica cambia de dirección en la esquina de la curva.",
    "C": "Las pendientes laterales son distintas: 3 a la izquierda y −2 a la derecha.",
    "D": "No se puede trazar una recta secante que pase por el punto (1, 4).",
}

OPCIONES_EJ3 = {
    "A": "El signo negativo indica que la posición del móvil disminuye.",
    "B": "El signo negativo indica que la posición del móvil aumenta.",
    "C": "El signo negativo indica que el móvil se detiene en ese instante.",
    "D": "El signo negativo indica que la posición del móvil es −5 m.",
}

OPCIONES_EJ4 = {
    "A": "La secante no toca la curva en t = 2: la tangente sí la toca.",
    "B": "La velocidad instantánea se calcula con la tangente y vale 0 en todo punto.",
    "C": "La secante da m/s y la velocidad instantánea se mide en m/s², así que no se pueden comparar.",
    "D": "La secante promedia un tramo; al acercar h a 0, su pendiente tiende a la tangente.",
}

_OPCIONES_NORM = {
    "EJ2": {k: _frase_limpia(v) for k, v in OPCIONES_EJ2.items()},
    "EJ3": {k: _frase_limpia(v) for k, v in OPCIONES_EJ3.items()},
    "EJ4": {k: _frase_limpia(v) for k, v in OPCIONES_EJ4.items()},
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


def verificar_ej1(ns):
    """Ejercicio 1: cociente incremental en t=2 y tendencia de los dos lados."""
    nombres = ["q_2_1", "q_2_0_1", "q_2_0_01", "q_2_menos_0_1",
               "q_2_menos_0_01", "expresion_h", "velocidad_2",
               "unidad_velocidad", "signo_velocidad", "coinciden_lados",
               "h_cero_valido", "explicacion_dos_lados"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, etiqueta in [
        ("q_2_1", 10.0, "h=1"),
        ("q_2_0_1", 8.2, "h=0,1"),
        ("q_2_0_01", 8.02, "h=0,01"),
        ("q_2_menos_0_1", 7.8, "h=−0,1"),
        ("q_2_menos_0_01", 7.98, "h=−0,01"),
    ]:
        if not _numero_igual(ns.get(nombre), esperado):
            fallas.append(
                "Revisá " + nombre + ": es (s(2+h)−s(2))/h con " + etiqueta
                + ". Usá s(t)=2t² y mirá el valor de s(2+h)."
            )
    if not _expresion_lineal_ok(ns.get("expresion_h"), "h", 2, 8):
        fallas.append(
            "Revisá expresion_h: al expandir 2(2+h)²−8 y dividir por h "
            "tiene que quedar una expresión lineal en h, con la variable h."
        )
    if not _numero_igual(ns.get("velocidad_2"), 8.0):
        fallas.append(
            "Revisá velocidad_2: es el número al que tienden las tasas "
            "cuando h se acerca a 0 por los dos lados."
        )
    if not _unidad_velocidad(ns.get("unidad_velocidad")):
        fallas.append(
            "Revisá unidad_velocidad: la tasa de s respecto de t va en "
            "metros por segundo (m/s), no en s/m."
        )
    if not _signo_positivo(ns.get("signo_velocidad")):
        fallas.append(
            "Revisá signo_velocidad: en t=2 la distancia a la base aumenta; "
            "la velocidad es positiva. Escribí positivo o positiva."
        )
    if _como_bool(ns.get("coinciden_lados")) is not True:
        fallas.append(
            "Revisá coinciden_lados: con h>0 los cocientes bajan hacia 8 "
            "y con h<0 suben hacia 8. Las dos tendencias coinciden."
        )
    if _como_bool(ns.get("h_cero_valido")) is not False:
        fallas.append(
            "Revisá h_cero_valido: si h=0, el cociente divide por cero. "
            "Se mira h cercano a 0, nunca h=0."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las cinco tasas, la expresión, la "
            "velocidad, la unidad, el signo y las decisiones. La explicación "
            "escrita (explicacion_dos_lados) no se corrige acá: revisala con "
            "los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: q(x) con pendientes laterales en x=1."""
    nombres = ["pendiente_izquierda", "pendiente_derecha", "hay_derivada_1",
               "hay_tangente_unica_1", "punto_interior_1", "es_continua_1",
               "hay_secantes_1", "letra_razon", "justificacion_razon"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _numero_igual(ns.get("pendiente_izquierda"), 3.0):
        fallas.append(
            "Revisá pendiente_izquierda: para x<1, q(x)=3x+1. La pendiente "
            "de esa recta es el coeficiente de x."
        )
    if not _numero_igual(ns.get("pendiente_derecha"), -2.0):
        fallas.append(
            "Revisá pendiente_derecha: para x≥1, q(x)=−2x+6. Mirá el "
            "coeficiente de x; el signo importa."
        )
    if _como_bool(ns.get("hay_derivada_1")) is not False:
        fallas.append(
            "Revisá hay_derivada_1: las pendientes laterales son 3 y −2, "
            "distintas. No hay una única tasa instantánea en x=1."
        )
    if _como_bool(ns.get("hay_tangente_unica_1")) is not False:
        fallas.append(
            "Revisá hay_tangente_unica_1: sin un único valor de pendiente, "
            "tampoco hay una única recta tangente en el punto de unión."
        )
    if _como_bool(ns.get("punto_interior_1")) is not True:
        fallas.append(
            "Revisá punto_interior_1: el dominio es [0,2]; x=1 queda en el "
            "interior y se puede mirar desde los dos lados."
        )
    if _como_bool(ns.get("es_continua_1")) is not True:
        fallas.append(
            "Revisá es_continua_1: q(1)=4 y los dos tramos llegan a 4. "
            "La función es continua, pero las pendientes laterales difieren."
        )
    if _como_bool(ns.get("hay_secantes_1")) is not True:
        fallas.append(
            "Revisá hay_secantes_1: sí hay secantes que pasan por (1,4) "
            "y otro punto de la curva. Lo que falta es una tangente única."
        )
    if not _letra_ok(ns.get("letra_razon"), "C", _OPCIONES_NORM["EJ2"]):
        fallas.append(
            "Revisá letra_razon: la función no tiene salto y la secante "
            "existe; lo que falla es que las pendientes laterales no coinciden."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las dos pendientes, las decisiones y "
            "la letra de la razón. La justificación escrita "
            "(justificacion_razon) no se corrige acá: revisala con los "
            "criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: secante/tangente en H(x)=x²+1 y velocidad/rapidez."""
    nombres = ["tipo_recta_A", "pendiente_recta_A", "tipo_recta_B",
               "pendiente_recta_B", "misma_recta", "velocidad_ej3",
               "signo_velocidad_ej3", "rapidez_ej3", "unidad_rapidez",
               "letra_signo", "explicacion_rectas"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _tipo_recta_ok(ns.get("tipo_recta_A"), "secante"):
        fallas.append(
            "Revisá tipo_recta_A: la recta pasa por (4,17) y (5,26), "
            "dos puntos de H(x)=x²+1."
        )
    if not _numero_igual(ns.get("pendiente_recta_A"), 9.0):
        fallas.append(
            "Revisá pendiente_recta_A: m=(26−17)/(5−4). Restá salidas y "
            "entradas en el mismo orden."
        )
    if not _tipo_recta_ok(ns.get("tipo_recta_B"), "tangente"):
        fallas.append(
            "Revisá tipo_recta_B: y=8x−15 toca a H en x=4 con la "
            "pendiente que sale del cociente incremental en ese punto."
        )
    if not _numero_igual(ns.get("pendiente_recta_B"), 8.0):
        fallas.append(
            "Revisá pendiente_recta_B: es el coeficiente de x en "
            "y=8x−15."
        )
    if _como_bool(ns.get("misma_recta")) is not False:
        fallas.append(
            "Revisá misma_recta: tienen pendientes distintas (9 y 8), así "
            "que no son la misma recta."
        )
    if not _numero_igual(ns.get("velocidad_ej3"), -5.0):
        fallas.append(
            "Revisá velocidad_ej3: el dato es −5 m/s; copiá el número con "
            "su signo."
        )
    if not _signo_negativo(ns.get("signo_velocidad_ej3")):
        fallas.append(
            "Revisá signo_velocidad_ej3: −5 es negativo. Escribí negativo "
            "o negativa (o el símbolo −)."
        )
    if not _numero_igual(ns.get("rapidez_ej3"), 5.0):
        fallas.append(
            "Revisá rapidez_ej3: la rapidez es el valor absoluto de la "
            "velocidad: |−5|=5."
        )
    if not _unidad_velocidad(ns.get("unidad_rapidez")):
        fallas.append(
            "Revisá unidad_rapidez: la rapidez también va en metros por "
            "segundo (m/s)."
        )
    if not _letra_ok(ns.get("letra_signo"), "A", _OPCIONES_NORM["EJ3"]):
        fallas.append(
            "Revisá letra_signo: una velocidad negativa indica que la "
            "posición del móvil disminuye en ese instante."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: los tipos de recta, las pendientes, "
            "la velocidad, el signo y la rapidez. La explicación escrita "
            "(explicacion_rectas) no se corrige acá: revisala con los "
            "criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): nueva trayectoria D(t)=3t² en t=2."""
    nombres = ["q4_1", "q4_0_1", "q4_0_01", "q4_menos_0_1",
               "q4_menos_0_01", "expresion_q4", "tasa_D",
               "unidad_tasa_D", "signo_tasa_D", "coinciden_D",
               "tangente_D", "letra_secante", "interpretacion_D",
               "limite_metodo"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, etiqueta in [
        ("q4_1", 15.0, "h=1"),
        ("q4_0_1", 12.3, "h=0,1"),
        ("q4_0_01", 12.03, "h=0,01"),
        ("q4_menos_0_1", 11.7, "h=−0,1"),
        ("q4_menos_0_01", 11.97, "h=−0,01"),
    ]:
        if not _numero_igual(ns.get(nombre), esperado):
            fallas.append(
                "Revisá " + nombre + ": es (D(2+h)−D(2))/h con " + etiqueta
                + ". Usá D(t)=3t² y mirá D(2+h)."
            )
    if not _expresion_lineal_ok(ns.get("expresion_q4"), "h", 3, 12):
        fallas.append(
            "Revisá expresion_q4: al expandir 3(2+h)²−12 y dividir por h "
            "tiene que quedar una expresión lineal en h, con la variable h."
        )
    if not _numero_igual(ns.get("tasa_D"), 12.0):
        fallas.append(
            "Revisá tasa_D: es el número al que tienden los cocientes "
            "cuando h se acerca a 0 por los dos lados."
        )
    if not _unidad_velocidad(ns.get("unidad_tasa_D")):
        fallas.append(
            "Revisá unidad_tasa_D: la tasa de D respecto de t va en "
            "metros por segundo (m/s)."
        )
    if not _signo_positivo(ns.get("signo_tasa_D")):
        fallas.append(
            "Revisá signo_tasa_D: D(2+h) aumenta cuando h pasa de negativo "
            "a positivo alrededor de 2; la tasa es positiva."
        )
    if _como_bool(ns.get("coinciden_D")) is not True:
        fallas.append(
            "Revisá coinciden_D: con h>0 los cocientes bajan hacia 12 y "
            "con h<0 suben hacia 12. Las dos tendencias coinciden."
        )
    if not _expresion_lineal_ok(ns.get("tangente_D"), "t", 12, -12):
        fallas.append(
            "Revisá tangente_D: tiene que ser la recta que pasa por "
            "(2,12) con pendiente 12. Podés escribir y=12+12(t−2) o "
            "y=12t−12."
        )
    if not _letra_ok(ns.get("letra_secante"), "D", _OPCIONES_NORM["EJ4"]):
        fallas.append(
            "Revisá letra_secante: la secante promedia un tramo; al "
            "acercar h a 0 su pendiente tiende a la tangente."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las cinco tasas, la expresión, la "
            "tasa instantánea, la unidad, el signo, la tangente y la razón. "
            "La interpretación y el límite escritos (interpretacion_D, "
            "limite_metodo) no se corrigen acá: revisalos con los criterios "
            "de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))
