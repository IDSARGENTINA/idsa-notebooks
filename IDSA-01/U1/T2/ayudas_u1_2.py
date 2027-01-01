"""Ayudas del notebook U1.2 · Tasa de cambio y pendiente (IDSA-01).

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


def _tiene_ars(texto):
    return ("ars" in texto or "peso" in texto or "$" in texto)


def _como_definida(valor):
    """Para la pregunta «¿está definida?»: acepta booleanos y sinónimos."""
    if isinstance(valor, bool):
        return valor
    t = _texto(valor).strip().strip(".")
    if "indefinid" in t or "no esta definida" in t or "no definida" in t:
        return False
    if t in ("no", "false", "falso", "sin definir"):
        return False
    if t in ("si", "true", "verdadero", "definida", "esta definida"):
        return True
    return None


def _signo_positivo(valor):
    """Reconoce una respuesta positiva y atiende la negación cercana.

    Acepta «positivo, no negativo»; rechaza «no es positivo» y «negativo».
    Quita primero las negaciones de lo negativo y después mira si la palabra
    positiva está negada (no / no es / no son / ni / nunca).
    """
    t = _texto(valor)
    t = re.sub(r"\b(?:no|ni)(?:\s+es)?\s+negativ[oa]s?\b", " ", t)
    if re.search(r"\bnegativ[oa]s?\b", t) or re.search(r"\bcero\b", t):
        return False
    for m in re.finditer(r"\bpositiv[oa]s?\b", t):
        previo = t[max(0, m.start() - 24):m.start()]
        if re.search(r"\b(?:no|ni|nunca)\s*,?\s*(?:(?:es|son)\s*,?\s*)?$", previo):
            continue
        return True
    return False


def _unidad_tasa(valor, unidad_salida):
    """True si el texto dice ARS por la unidad pedida, en ese orden exacto.

    Ejemplos aceptados: «ARS/bulto», «pesos por bulto», «ARS por km».
    Se rechazan las unidades invertidas como «bultos/ARS» o «km/ARS».
    """
    t = _texto(valor).strip().strip(".").replace("$", "ars")
    t = re.sub(r"\s+", " ", t)
    destinos = {
        "bulto": r"bultos?",
        "km": r"(?:km|kilometros?|kilometro)",
        "hora": r"(?:h|hs?|horas?)",
    }
    destino = destinos.get(unidad_salida, re.escape(unidad_salida))
    patron = (r"(?:ars|pesos?)\s*(?:/|por)\s*(?:cada\s+)?" + destino
              + r"(?:\s+(?:adicional(?:es)?|extra))?")
    return re.fullmatch(patron, t) is not None


def _unidad_hora(valor):
    """True si el texto dice ARS por hora, en ese orden."""
    return _unidad_tasa(valor, "hora")


def _unidad_litro_hora(valor):
    """True si el texto dice litros por hora, en ese orden."""
    t = _texto(valor).strip().strip(".")
    t = re.sub(r"\s+", " ", t)
    return re.fullmatch(
        r"(?:l|litros?|litro)\s*(?:/|por)\s*(?:h|hs?|horas?)"
        r"(?:\s+(?:adicional(?:es)?|extra))?",
        t,
    ) is not None


def _frase_limpia(texto):
    """Solo letras minúsculas y espacios: sin acentos ni puntuación."""
    limpio = re.sub(r"[^a-z ]", " ", _texto(texto))
    return re.sub(r"\s+", " ", limpio).strip()


OPCIONES_EJ1 = {
    "A": "G es lineal: cada secante del gráfico tiene la misma pendiente.",
    "B": "G no es lineal: el cociente ΔG/Δn cambia según los extremos del tramo.",
    "C": "La tasa cambia porque los tramos comparados tienen distinto ancho.",
    "D": "La tasa cambia porque G es creciente y sus valores crecen cada vez más.",
}

OPCIONES_M2 = {
    "A": "Cada peso que se paga permite recorrer 300 km más.",
    "B": "El costo del servicio es de 300 ARS, sea cual sea la distancia.",
    "C": "Cada kilómetro adicional hace que el costo suba 300 ARS.",
    "D": "La ordenada al origen de la recta de S es de 300 ARS.",
}

OPCIONES_B2 = {
    "A": "Es la tarifa que se cobraría por un recorrido de 0 km, aunque no se ofrece.",
    "B": "Es la tasa de cambio: 800 ARS por cada kilómetro recorrido.",
    "C": "Es el valor de S cuando k = 10 km; o sea, el costo máximo del servicio.",
    "D": "Es la ordenada al origen de la recta extendida, no una tarifa de 0 km.",
}

OPCIONES_EJ4 = {
    "A": "G no es lineal: la tasa promedio cambia según el tramo y no sirve para otro salto.",
    "B": "La tasa de C es constante; por eso también se puede usar en cualquier tramo de G del dominio.",
    "C": "Las tasas de G están en ARS/bulto y las de C en ARS/km; por eso no se comparan.",
    "D": "La tasa de un tramo corto es la que vale para cada salto de un bulto en G.",
}

_OPCIONES_NORM = {
    "EJ1": {k: _frase_limpia(v) for k, v in OPCIONES_EJ1.items()},
    "M2": {k: _frase_limpia(v) for k, v in OPCIONES_M2.items()},
    "B2": {k: _frase_limpia(v) for k, v in OPCIONES_B2.items()},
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
    """Ejercicio 1: tasa promedio de G entre 2 y 5, y entre 6 y 10 bultos."""
    nombres = ["tasa_g_2_5", "tasa_g_6_10", "unidad_tasa", "signo_tasas",
               "razon_cambio_g", "explicacion_g"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _numero_igual(ns.get("tasa_g_2_5"), 140.0):
        fallas.append(
            "Revisá tasa_g_2_5: es ΔG/Δn entre n=2 y n=5. Mirá G(2) y G(5) "
            "en la tabla y restá en el mismo orden."
        )
    if not _numero_igual(ns.get("tasa_g_6_10"), 320.0):
        fallas.append(
            "Revisá tasa_g_6_10: es ΔG/Δn entre n=6 y n=10. Cuidado con el "
            "ancho del tramo: 10−6."
        )
    if not _unidad_tasa(ns.get("unidad_tasa"), "bulto"):
        fallas.append(
            "Revisá unidad_tasa: la tasa de G se escribe como salida por "
            "entrada: ARS por bulto (no bultos por ARS)."
        )
    if not _signo_positivo(ns.get("signo_tasas")):
        fallas.append(
            "Revisá signo_tasas: G crece cuando n crece, así que las dos "
            "tasas son positivas. Escribí positivo o positiva."
        )
    if not _letra_ok(ns.get("razon_cambio_g"), "B", _OPCIONES_NORM["EJ1"]):
        fallas.append(
            "Revisá razon_cambio_g: G(n)=20n² no es lineal; el cociente "
            "ΔG/Δn cambia al cambiar los extremos del tramo."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las dos tasas, la unidad, el signo y "
            "la razón. Las respuestas escritas (explicacion_g) no se corrigen "
            "acá: revisalas con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _ecuacion_servicio_ok(valor):
    """Acepta S(k)=800+300k o S(k)=300k+800, con k como variable.

    Exige el coeficiente 300 multiplicando a k y la ordenada 800; rechaza
    «800k+300» y también una ecuación sin la variable k.
    """
    t = _texto(valor).replace("−", "-").replace("–", "-")
    t = t.replace(" ", "").replace("*", "").replace("·", "").replace("×", "")
    if "=" not in t:
        return False
    lado = t.split("=", 1)[1].rstrip(".")
    lado = re.sub(r"\(?(?:ars|pesos?)\)?$", "", lado)
    m = re.fullmatch(r"800(?:\.0+)?\+(\d+(?:\.\d+)?)k", lado)
    if m:
        return abs(float(m.group(1)) - 300.0) < 1e-9
    m = re.fullmatch(r"(\d+(?:\.\d+)?)k\+800(?:\.0+)?", lado)
    return bool(m and abs(float(m.group(1)) - 300.0) < 1e-9)


def verificar_ej2(ns):
    """Ejercicio 2: ecuación de Grúa del Valle a partir de dos puntos."""
    nombres = ["m_servicio", "b_servicio", "ecuacion_servicio",
               "valor_verificado", "letra_m", "letra_b",
               "interpretacion_servicio"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _numero_igual(ns.get("m_servicio"), 300.0):
        fallas.append(
            "Revisá m_servicio: m = (S(8)−S(2))/(8−2). Restá las salidas y "
            "las entradas en el mismo orden."
        )
    if not _numero_igual(ns.get("b_servicio"), 800.0):
        fallas.append(
            "Revisá b_servicio: reemplazá un punto en S(k) = m·k + b y "
            "despejá b."
        )
    if not _ecuacion_servicio_ok(ns.get("ecuacion_servicio")):
        fallas.append(
            "Revisá ecuacion_servicio: escribí S(k) = m·k + b con la variable "
            "k y los dos números que obtuviste. El número que multiplica a k "
            "es la pendiente; el que no tiene k es la ordenada."
        )
    if not _numero_igual(ns.get("valor_verificado"), 3800.0):
        fallas.append(
            "Revisá valor_verificado: reemplazá k=10 en tu ecuación y "
            "compará con la regla del servicio."
        )
    if not _letra_ok(ns.get("letra_m"), "C", _OPCIONES_NORM["M2"]):
        fallas.append(
            "Revisá letra_m: m es la tasa de cambio; mirá cuánto cambia "
            "el costo por cada km adicional."
        )
    if not _letra_ok(ns.get("letra_b"), "D", _OPCIONES_NORM["B2"]):
        fallas.append(
            "Revisá letra_b: b es la ordenada al origen de la recta "
            "extendida; el dominio del servicio empieza en 1 km."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: la pendiente, la ordenada al origen, "
            "la ecuación, la verificación y las letras. La interpretación "
            "escrita (interpretacion_servicio) no se corrige acá: revisala "
            "con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: pendiente cero, negativa y no definida."""
    nombres = ["tasa_cero", "es_funcion_cero", "unidad_cero",
               "tasa_negativa", "unidad_negativa", "interpretacion_negativa",
               "definida_vertical", "es_funcion_vertical"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _numero_igual(ns.get("tasa_cero"), 0.0):
        fallas.append(
            "Revisá tasa_cero: E(h)=900 da la misma salida en las dos "
            "entradas. ¿Cuánto vale ΔE? ¿Y ΔE/Δh?"
        )
    if _como_bool(ns.get("es_funcion_cero")) is not True:
        fallas.append(
            "Revisá es_funcion_cero: una recta horizontal es una función "
            "constante; cada entrada tiene una salida."
        )
    if not _unidad_hora(ns.get("unidad_cero")):
        fallas.append(
            "Revisá unidad_cero: la tasa de E se escribe en ARS por hora "
            "(no horas por ARS)."
        )
    if not _numero_igual(ns.get("tasa_negativa"), -6.0):
        fallas.append(
            "Revisá tasa_negativa: usá ΔV/Δt con V(1) y V(6) de la fórmula; "
            "el orden de la resta importa."
        )
    if not _unidad_litro_hora(ns.get("unidad_negativa")):
        fallas.append(
            "Revisá unidad_negativa: la tasa de V se escribe en litros por "
            "hora (no horas por litro)."
        )
    if _como_definida(ns.get("definida_vertical")) is not False:
        fallas.append(
            "Revisá definida_vertical: si x₁=x₂, entonces Δx=0 y no se "
            "puede dividir por cero. Podés escribir False o «indefinida»."
        )
    if _como_bool(ns.get("es_funcion_vertical")) is not False:
        fallas.append(
            "Revisá es_funcion_vertical: la entrada x=4 tiene dos salidas, "
            "3 y 7; mirá la prueba de la recta vertical de U1.1."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las tasas, las unidades y las "
            "decisiones. La explicación escrita del signo "
            "(interpretacion_negativa) no se corrige acá: revisala con los "
            "criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): comparar C(d) y G(n) sin mezclar unidades."""
    nombres = ["tasa_c_1_10", "tasa_g_3_5", "tasa_g_7_9",
               "unidad_c", "unidad_g", "tasa_c_constante",
               "tasa_g_constante", "se_comparan", "razon_proyectar",
               "recomendacion", "limite"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _numero_igual(ns.get("tasa_c_1_10"), 150.0):
        fallas.append(
            "Revisá tasa_c_1_10: es ΔC/Δd entre d=1 y d=10. Usá C(1) y "
            "C(10) de la tabla."
        )
    if not _numero_igual(ns.get("tasa_g_3_5"), 160.0):
        fallas.append(
            "Revisá tasa_g_3_5: es ΔG/Δn entre n=3 y n=5. El ancho del "
            "tramo es 5−3."
        )
    if not _numero_igual(ns.get("tasa_g_7_9"), 320.0):
        fallas.append(
            "Revisá tasa_g_7_9: es ΔG/Δn entre n=7 y n=9. El ancho del "
            "tramo es 9−7."
        )
    if not _unidad_tasa(ns.get("unidad_c"), "km"):
        fallas.append(
            "Revisá unidad_c: la tasa de C se escribe en ARS por km "
            "(no km por ARS)."
        )
    if not _unidad_tasa(ns.get("unidad_g"), "bulto"):
        fallas.append(
            "Revisá unidad_g: la tasa de G se escribe en ARS por bulto "
            "(no bultos por ARS)."
        )
    if _como_bool(ns.get("tasa_c_constante")) is not True:
        fallas.append(
            "Revisá tasa_c_constante: C es lineal con pendiente distinta "
            "de cero; su tasa no cambia de un tramo a otro."
        )
    if _como_bool(ns.get("tasa_g_constante")) is not False:
        fallas.append(
            "Revisá tasa_g_constante: las tasas de G entre 3 y 5, y entre "
            "7 y 9 no son iguales; G no es lineal."
        )
    if _como_bool(ns.get("se_comparan")) is not False:
        fallas.append(
            "Revisá se_comparan: 150 ARS/km dice cuánto cambia C por km y "
            "160 ARS/bulto, cuánto cambia G por bulto. Son unidades "
            "distintas: no se comparan numéricamente."
        )
    if not _letra_ok(ns.get("razon_proyectar"), "A", _OPCIONES_NORM["EJ4"]):
        fallas.append(
            "Revisá razon_proyectar: G no es lineal; su tasa promedio "
            "cambia con el tramo, así que no se puede usar la de entre "
            "3 y 5 en otro salto."
        )
    if not fallas:
        _reportar(
            True,
            "Lo automático está bien: las tasas, las unidades, las "
            "decisiones y la razón. La recomendación y el límite escritos "
            "no se corrigen acá: revisalos con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", _lista_fallas(fallas))
