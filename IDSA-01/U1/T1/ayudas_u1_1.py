"""Ayudas del notebook U1.1 · Funciones y sus gráficos (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta cerrada
no es correcta. El marcador ___ queda definido acá para que una celda de
ejercicio sin completar no corte con un NameError.

Las justificaciones escritas de dos líneas no se corrigen solas: la
verificación comprueba las decisiones, las razones elegidas (letras) y los
conjuntos; el texto libre se revisa con los criterios de la solución.
"""
from __future__ import annotations

import hashlib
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


def _huella(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


ALL_REAL = "(-inf,inf)"
UNION_SIN_CERO = "(-inf,0)u(0,inf)"


def _norm_intervalo(valor):
    """Normaliza un intervalo para comparar formas equivalentes.

    Acepta, entre otras: ``∞``/``inf``/``infinito``, ``+∞``, signo menos
    tipográfico, separador ``,`` o ``;``, espacios, punto final, delimitadores
    LaTeX como ``\\(…\\)`` o ``\\left(…\\right)``, y ``ℝ`` o ``(-∞, ∞)``.
    """
    t = _texto(valor).strip()
    # Las mismas secuencias \(...\) o \[...\] pueden ser delimitadores de
    # LaTeX alrededor del intervalo; si el interior no trae paréntesis, se
    # los ponemos para que quede la notación de intervalo.
    if t.startswith("\\(") and t.endswith("\\)"):
        t = t[2:-2].strip()
        if not t.startswith(("(", "[", "]")):
            t = "(" + t + ")"
    elif t.startswith("\\[") and t.endswith("\\]"):
        t = t[2:-2].strip()
        if not t.startswith(("(", "[")):
            t = "(" + t + ")"
    for s in ("\\left", "\\right", "\\bigl", "\\bigr"):
        t = t.replace(s, "")
    t = t.replace("$", "")
    t = re.sub(r"\\mathbb\s*\{\s*r\s*\}", "r", t)
    t = re.sub(r"\\mathbb\s*r\b", "r", t)
    t = t.replace("\\infty", "∞").replace("infinito", "∞")
    t = t.replace("∞", "inf")
    t = t.replace("−", "-").replace("–", "-").replace("—", "-")
    t = t.replace("∖", "-").replace("\\setminus", "-")
    for s in ("\\,", "\\;", "\\!", "\\ ", "\\quad", "\\qquad"):
        t = t.replace(s, "")
    t = t.replace("+", "").replace(";", ",")
    t = t.replace("∪", "u").replace("\\cup", "u")
    t = re.sub(r"\s+", "", t)
    t = t.rstrip(".")
    if t in ("r", "reales", "ℝ"):
        return ALL_REAL
    if re.fullmatch(r"(?:r|reales|ℝ)(?:\\|-)?\{0\}", t):
        return UNION_SIN_CERO
    return t


# Huellas (sha256) de las respuestas canónicas ya normalizadas.
HUELLAS_EJ2 = {
    "dom_p": _huella(UNION_SIN_CERO),
    "img_p": _huella(UNION_SIN_CERO),
    "dom_q": _huella(ALL_REAL),
    "img_q": _huella("[0,inf)"),
    "dom_r": _huella(ALL_REAL),
    "img_r": _huella("[0,inf)"),
    "dom_s": _huella(ALL_REAL),
    "img_s": _huella(ALL_REAL),
}

HUELLAS_EJ3 = {
    "dom_A": _huella("[-1,3]"),
    "img_A": _huella("[-3,5]"),
    "dom_B": _huella("[0,9)"),
    "img_B": _huella("[0,3)"),
}

HUELLAS_EJ4 = {
    "dom_abono": _huella("[0,inf)"),
    "img_abono": _huella("[500,inf)"),
}

AYUDAS_INTERVALO = {
    "dom_p": "Revisá dom_p: el denominador no puede ser 0; escribí el "
             "dominio natural como dos tramos separados por ∪.",
    "img_p": "Revisá img_p: para t ≠ 0, 1/t no vale 0. ¿Qué signos puede "
             "tomar la salida?",
    "dom_q": "Revisá dom_q: |t| se puede calcular para cualquier real. "
             "Si es todo ℝ, podés escribir ℝ o (-∞, ∞).",
    "img_q": "Revisá img_q: |t| da valores no negativos y cada no negativo "
             "se alcanza.",
    "dom_r": "Revisá dom_r: t² se puede calcular para cualquier real.",
    "img_r": "Revisá img_r: t² vale 0 en t = 0 y crece sin tope.",
    "dom_s": "Revisá dom_s: 3t + 1 es una función lineal no constante: "
             "se puede evaluar para cualquier real.",
    "img_s": "Revisá img_s: una función lineal no constante (m = 3 ≠ 0) "
             "recorre todos los reales.",
    "dom_A": "Revisá dom_A: mirá la sombra del segmento sobre el eje "
             "horizontal y si los dos extremos están llenos.",
    "img_A": "Revisá img_A: calculá y = 2x - 1 en x = -1 y en x = 3.",
    "dom_B": "Revisá dom_B: mirá el extremo derecho del gráfico: "
             "¿el punto está lleno o vacío?",
    "img_B": "Revisá img_B: si el extremo abierto del dominio queda "
             "afuera, su valor de salida también queda afuera.",
}


def _revisar_intervalos(ns, campos, huellas, ejercicio, bien):
    if not _pedir_celda(ns, campos, ejercicio):
        return
    malos = []
    for campo in campos:
        normalizada = _norm_intervalo(ns.get(campo))
        if _huella(normalizada) != huellas[campo]:
            malos.append(campo)
    if not malos:
        _reportar(True, bien, "")
        return
    detalle = " ".join(AYUDAS_INTERVALO[c] for c in malos)
    if any("inf]" in _norm_intervalo(ns.get(c)) for c in malos):
        detalle += (" El infinito va con paréntesis: no es un número "
                    "que se alcance.")
    if any(any(s in _norm_intervalo(ns.get(c)) for s in ("<", ">", "≤", "≥"))
           for c in malos):
        detalle += (" Escribilo con corchetes y paréntesis, no con "
                    "desigualdades.")
    _reportar(False, "", detalle)


def verificar_ej1(ns):
    """Ejercicio 1: tres puntos del gráfico de Biciparto y sus unidades."""
    nombres = ["punto_1", "punto_2", "punto_3",
               "variable_entrada", "variable_salida", "unidades"]
    if not _pedir_celda(ns, nombres, "1"):
        return

    def par_ok(valor, esperado):
        try:
            a, b = valor
            return (abs(float(a) - esperado[0]) < 1e-9
                    and abs(float(b) - esperado[1]) < 1e-9)
        except Exception:
            return False

    esperados = [(8, 9), (11, 14), (13, 3)]
    puntos_ok = all(
        par_ok(ns[n], e)
        for n, e in zip(["punto_1", "punto_2", "punto_3"], esperados)
    )
    entrada = _texto(ns.get("variable_entrada"))
    salida = _texto(ns.get("variable_salida"))
    unidades = _texto(ns.get("unidades"))
    nombres_ok = (
        ("hora" in entrada or "tiempo" in entrada or entrada == "h")
        and "bicicleta" in salida
    )
    unidades_ok = (
        ("hora" in unidades or re.search(r"\bh\b", unidades) is not None)
        and "bicicleta" in unidades
    )
    if puntos_ok and nombres_ok and unidades_ok:
        _reportar(
            True,
            "¡Bien! Leíste tres puntos con su entrada, su salida y sus "
            "unidades.",
            "",
        )
        return
    fallas = []
    if not puntos_ok:
        fallas.append(
            "Revisá los puntos: cada tupla es (hora, bicicletas). "
            "El primero es a las 8:00, el segundo a las 11:00 y el "
            "tercero a las 13:00."
        )
    if not nombres_ok:
        fallas.append(
            "Mirá los rótulos: la hora es la entrada (eje horizontal) "
            "y las bicicletas disponibles, la salida."
        )
    if not unidades_ok:
        fallas.append(
            "Las unidades salen de los ejes: horas para la entrada y "
            "bicicletas para la salida."
        )
    _reportar(False, "", " ".join(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: dominio e imagen naturales de 1/t, |t|, t² y 3t + 1."""
    _revisar_intervalos(
        ns,
        ["dom_p", "img_p", "dom_q", "img_q",
         "dom_r", "img_r", "dom_s", "img_s"],
        HUELLAS_EJ2,
        "2",
        "¡Muy bien! Los ocho conjuntos del Ejercicio 2 están correctos.",
    )


def verificar_ej3(ns):
    """Ejercicio 3: dominio e imagen de los dos gráficos."""
    _revisar_intervalos(
        ns,
        ["dom_A", "img_A", "dom_B", "img_B"],
        HUELLAS_EJ3,
        "3",
        "¡Muy bien! Leíste las sombras de los dos gráficos y el extremo "
        "abierto.",
    )


def _conjunto_numerico(valor):
    """Convierte un set, lista o texto con llaves en un conjunto de floats.

    Acepta puntos suspensivos de una progresión de enteros, como
    ``{8, 9, …, 13}`` o ``{8, …, 13}``, y las llaves escapadas de LaTeX.
    """
    if valor is None or isinstance(valor, Falta):
        return None
    if isinstance(valor, (set, frozenset, list, tuple)):
        try:
            return {float(v) for v in valor}
        except (TypeError, ValueError):
            return None
    if not isinstance(valor, str):
        return None
    t = _texto(valor).strip()
    t = t.replace("−", "-").replace("–", "-")
    t = t.replace("\\left", "").replace("\\right", "")
    t = t.replace("\\{", "{").replace("\\}", "}")
    t = t.replace("\\ldots", "…").replace("\\dots", "…")
    t = t.replace("...", "…")
    t = t.replace(" ", "")
    t = t.rstrip(".")
    if not (t.startswith("{") and t.endswith("}")):
        return None
    interior = t[1:-1].strip()
    if not interior:
        return set()
    partes = [p for p in interior.split(",") if p != ""]
    if any("…" in p for p in partes):
        numeros = []
        for p in partes:
            if "…" in p:
                continue
            try:
                numeros.append(float(p))
            except ValueError:
                return None
        if len(numeros) < 2:
            return None
        inicio, fin = numeros[0], numeros[-1]
        if not float(inicio).is_integer() or not float(fin).is_integer():
            return None
        paso = 1
        if len(numeros) >= 3:
            diferencia = numeros[1] - numeros[0]
            if not float(diferencia).is_integer():
                return None
            paso = int(diferencia)
        if paso == 0:
            return None
        if (paso > 0 and fin < inicio) or (paso < 0 and fin > inicio):
            return None
        tope = int(fin) + (1 if paso > 0 else -1)
        return {float(n) for n in range(int(inicio), tope, paso)}
    numeros = []
    for parte in partes:
        try:
            numeros.append(float(parte))
        except ValueError:
            return None
    return set(numeros)


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor)
    if texto in ("true", "verdadero", "si", "1"):
        return True
    if texto in ("false", "falso", "no", "0"):
        return False
    return None


OPCIONES_RAZON = {
    "A": "hay dos entradas distintas con la misma salida",
    "B": "cada entrada admisible tiene una única salida",
    "C": "hay una misma entrada con dos salidas distintas",
    "D": "la salida cambia cuando cambia la entrada",
}

RAZON_ESPERADA = {
    "razon_tabla": "C",
    "razon_abono": "B",
    "razon_grafica": "C",
    "razon_ecuacion": "C",
}

AYUDA_RAZON = {
    "razon_tabla": "Revisá razon_tabla: buscá una hora que aparezca con dos "
                   "cantidades distintas. Elegí la letra de esa condición.",
    "razon_abono": "Revisá razon_abono: para cada h ≥ 0, la fórmula da una "
                  "sola salida. Elegí la letra que lo diga.",
    "razon_grafica": "Revisá razon_grafica: pasá una recta vertical por las "
                    "entradas dibujadas: ¿hay alguna que corte dos puntos?",
    "razon_ecuacion": "Revisá razon_ecuacion: probá x = 3 en y² = x + 1; "
                     "¿cuántos valores de y obtenés?",
}


def _frase_limpia(texto):
    """Solo letras minúsculas y espacios: sin acentos ni puntuación."""
    limpio = re.sub(r"[^a-z ]", " ", _texto(texto))
    return re.sub(r"\s+", " ", limpio).strip()


_OPCIONES_RAZON_LIMPIA = {
    letra: _frase_limpia(texto) for letra, texto in OPCIONES_RAZON.items()
}


def _letra(valor, campo=None):
    """Devuelve la letra elegida (A-D) o None.

    Acepta la letra sola (con punto o paréntesis), «opción B» y el texto
    completo de la opción, con acentos o sin ellos, con o sin la letra
    delante (por ejemplo «B. Cada entrada admisible tiene una única salida»).
    """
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
        letra = m.group(1).upper()
        if resto == _OPCIONES_RAZON_LIMPIA[letra]:
            return letra
        for otra, frase in _OPCIONES_RAZON_LIMPIA.items():
            if resto == frase:
                return otra
    limpia = _frase_limpia(t)
    for letra, frase in _OPCIONES_RAZON_LIMPIA.items():
        if limpia == frase:
            return letra
    return None


def _justificacion_escrita(valor):
    """Solo comprueba que haya un texto; no juzga su contenido."""
    return len(_texto(valor).strip()) >= 10


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): Biciparto, cuatro relaciones."""
    nombres = [
        "es_funcion_tabla", "es_funcion_abono", "es_funcion_grafica",
        "es_funcion_ecuacion",
        "razon_tabla", "razon_abono", "razon_grafica", "razon_ecuacion",
        "dom_tabla", "img_tabla", "dom_abono", "img_abono",
        "justificacion_tabla", "justificacion_abono",
    ]
    if not _pedir_celda(ns, nombres, "4"):
        return
    tabla = ns.get("biciparto")
    if tabla is None:
        _reportar(
            False,
            "",
            "Falta la tabla `biciparto`: ejecutá la celda que la crea "
            "antes de verificar.",
        )
        return

    esperado_dom = {float(v) for v in tabla["hora"].unique()}
    esperado_img = {float(v) for v in tabla["bicicletas"].unique()}
    dom_tabla = _conjunto_numerico(ns.get("dom_tabla"))
    img_tabla = _conjunto_numerico(ns.get("img_tabla"))
    dom_abono = _norm_intervalo(ns.get("dom_abono"))
    img_abono = _norm_intervalo(ns.get("img_abono"))

    esperadas_bool = {
        "es_funcion_tabla": False,
        "es_funcion_abono": True,
        "es_funcion_grafica": False,
        "es_funcion_ecuacion": False,
    }
    ayuda_bool = {
        "es_funcion_tabla": "agrupá por hora y mirá si alguna hora trae "
                            "dos cantidades distintas.",
        "es_funcion_abono": "para cada h ≥ 0, ¿cuántas salidas da la "
                            "fórmula C(h)?",
        "es_funcion_grafica": "pasá una recta vertical por cada x dibujada: "
                              "¿cuántos puntos corta?",
        "es_funcion_ecuacion": "buscá un x que te dé dos valores de y.",
    }

    fallas = []
    for campo, esperado in esperadas_bool.items():
        if _como_bool(ns.get(campo)) is not esperado:
            fallas.append("Revisá " + campo + ": " + ayuda_bool[campo])
    for campo, esperada in RAZON_ESPERADA.items():
        letra = _letra(ns.get(campo), campo)
        if letra is None:
            fallas.append(
                "En " + campo + " escribí una letra (A, B, C o D); "
                "también vale copiar el texto exacto de la opción."
            )
        elif letra != esperada:
            fallas.append(AYUDA_RAZON[campo])
    if dom_tabla != esperado_dom:
        fallas.append(
            "Revisá dom_tabla: son las horas distintas que aparecen en "
            "la tabla, entre llaves y sin repetir."
        )
    if img_tabla != esperado_img:
        fallas.append(
            "Revisá img_tabla: son las cantidades distintas que aparecen, "
            "entre llaves y sin repetir."
        )
    if _huella(dom_abono) != HUELLAS_EJ4["dom_abono"]:
        fallas.append(
            "Revisá dom_abono: h puede ser cualquier real con h ≥ 0. "
            "Escribilo en intervalos."
        )
    if _huella(img_abono) != HUELLAS_EJ4["img_abono"]:
        fallas.append(
            "Revisá img_abono: C(h) = 500 + 300h arranca en 500 y "
            "crece sin tope cuando h crece. Escribilo en intervalos."
        )
    if not _justificacion_escrita(ns.get("justificacion_tabla")):
        fallas.append(
            "Revisá justificacion_tabla: escribí una o dos líneas que "
            "expliquen por qué la tabla no es función."
        )
    if not _justificacion_escrita(ns.get("justificacion_abono")):
        fallas.append(
            "Revisá justificacion_abono: escribí una o dos líneas que "
            "expliquen por qué el abono sí es función."
        )
    if any("inf]" in _norm_intervalo(ns.get(n))
           for n in ("dom_abono", "img_abono")):
        fallas.append(
            "El infinito va con paréntesis: no es un número que se alcance."
        )

    if not fallas:
        _reportar(
            True,
            "¡Muy bien! Las cuatro decisiones, las cuatro razones, los "
            "conjuntos y los intervalos están correctos. La verificación "
            "no evalúa el texto libre de las justificaciones: comparalo "
            "con los criterios de la solución.",
            "",
        )
    else:
        _reportar(False, "", " ".join(fallas))
