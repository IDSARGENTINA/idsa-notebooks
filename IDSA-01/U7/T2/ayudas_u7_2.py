"""Ayudas del notebook U7.2 · Interpretación de coeficientes.

Verificadores de cambios condicionales, escenarios, práctica, comparación de
magnitudes, beta0, centrado, escala, simple vs múltiple, multicolinealidad y
límites. Con IDSA_VALIDAR=1 falla si la respuesta es incorrecta; ___ queda
definido para que una celda incompleta no corte.
"""
from __future__ import annotations

import ast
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




def _frase_limpia(texto):
    limpio = re.sub(r"[^a-z ]", " ", _texto(texto))
    return re.sub(r"\s+", " ", limpio).strip()


def _letra_ok(valor, esperada):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    t = t.replace("opcion", "")
    return t in (esperada.lower(), "(" + esperada.lower() + ")",
                 "[" + esperada.lower() + "]")


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _normaliza_expresion(valor):
    """Normaliza potencias, signos y multiplicación implícita sencilla."""
    t = str(valor).replace("²", "**2").replace("³", "**3")
    t = t.replace("⁴", "**4").replace("⁵", "**5")
    t = re.sub(r"\bE\s*[′']\s*\(", "eprima(", t)
    t = re.sub(r"\bB\s*[′']\s*\(", "bprima(", t)
    t = re.sub(r"\bE\s*\(", "emodel(", t)
    t = re.sub(r"\bB\s*\(", "bmodel(", t)
    t = _texto(t)
    if "=" in t:
        t = t.rsplit("=", 1)[1]
    t = t.replace("−", "-").replace("–", "-")
    t = t.replace("·", "*").replace("×", "*").replace("÷", "/")
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    t = t.replace("^", "**")
    t = re.sub(r"(\d)\s*([a-z(])", r"\1*\2", t)
    for par in ("xy", "yx", "bd", "db"):
        t = t.replace(par, par[0] + "*" + par[1])
    t = re.sub(r"\)\s*([a-z0-9(])", r")*\1", t)
    t = re.sub(r"(?<![a-z])([a-z])\s*\(", r"\1*(", t)
    return t.strip()


def _eval_ast(nodo, env):
    """Evalúa un AST restringido: números, variables, + - * / ** y funciones."""
    if isinstance(nodo, ast.Expression):
        return _eval_ast(nodo.body, env)
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return float(nodo.value)
    if isinstance(nodo, ast.Name):
        if nodo.id not in env:
            raise ValueError("variable desconocida: " + nodo.id)
        return env[nodo.id]
    if isinstance(nodo, ast.UnaryOp):
        v = _eval_ast(nodo.operand, env)
        if isinstance(nodo.op, ast.USub):
            return -v
        if isinstance(nodo.op, ast.UAdd):
            return v
        raise ValueError("unary")
    if isinstance(nodo, ast.BinOp):
        a = _eval_ast(nodo.left, env)
        b = _eval_ast(nodo.right, env)
        if isinstance(nodo.op, ast.Add):
            return a + b
        if isinstance(nodo.op, ast.Sub):
            return a - b
        if isinstance(nodo.op, ast.Mult):
            return a * b
        if isinstance(nodo.op, ast.Div):
            return a / b
        if isinstance(nodo.op, ast.Pow):
            return a ** b
        raise ValueError("binop")
    if isinstance(nodo, ast.Call):
        if (not isinstance(nodo.func, ast.Name) or len(nodo.args) != 1
                or nodo.keywords):
            raise ValueError("llamada")
        fin = env.get(nodo.func.id)
        if not callable(fin):
            raise ValueError("función desconocida")
        return fin(_eval_ast(nodo.args[0], env))
    raise ValueError("nodo")




def _expresion_bi_ok(valor, esperado, puntos, nombres=("x", "y"), tol=1e-7):
    """Evalúa una expresión en varios puntos de dos variables."""
    t = _normaliza_expresion(valor)
    try:
        arbol = ast.parse(t, mode="eval")
    except SyntaxError:
        return False
    for punto in puntos:
        env = {"e": math.e, "ln": math.log, "log": math.log,
               "exp": math.exp, "sqrt": math.sqrt}
        env.update({n: float(v) for n, v in zip(nombres, punto)})
        try:
            a = _eval_ast(arbol, env)
            b = float(esperado(*punto))
        except (ValueError, TypeError, ZeroDivisionError, OverflowError,
                KeyError):
            return False
        if not (math.isfinite(a) and math.isclose(a, b, rel_tol=tol,
                                                   abs_tol=tol)):
            return False
    return True



def _coincide_expresion_numero(valor, numero, punto, tol=1e-3,
                               nombres=("x", "y")):
    """Compara el valor de una expresión en un punto con el número informado."""
    try:
        n = float(str(numero).replace(",", ".").strip())
    except (TypeError, ValueError):
        try:
            t = _normaliza_expresion(numero)
            arbol = ast.parse(t, mode="eval")
            n = _eval_ast(arbol, {"e": math.e, "sqrt": math.sqrt})
        except (SyntaxError, ValueError, TypeError, ZeroDivisionError):
            return False
    return _expresion_bi_ok(valor, lambda *_: n, [punto],
                            nombres=nombres, tol=tol)

def _signo_positivo(valor):
    t = _texto(valor).strip().replace("−", "-")
    if t in {"positivo", "positiva", "+", "mas", "crece", "creciente"}:
        return True
    if t in {"negativo", "negativa", "-", "menos", "decrece", "decreciente"}:
        return False
    return None


def _dominio_R2_ok(valor):
    t = str(valor).replace("²", "2").replace("^", "")
    t = _texto(t).replace(" ", "").replace("ℝ", "r")
    return t in {"r2", "rxr", "r×r", "todoslosreales", "planoreales"}


def _dominio_suma_pos_ok(valor):
    t = _texto(valor).replace(" ", "").replace("−", "-")
    t = t.replace("(", "").replace(")", "")
    return t in {"x+y>0", "y>-x", "x>-y", "0<x+y"}


def _unidad_ok2(valor, esperado):
    def norm(x):
        z = _texto(x).replace(" ", "").replace("por", "/")
        z = z.replace("**2", "2").replace("^2", "2").replace("²", "2")
        return z.replace("·", "").replace("*", "").replace("(", "").replace(")", "")
    return norm(valor) == norm(esperado)




def _constante_ok(valor, esperado, tol=1e-3):
    """Acepta un número o una expresión constante (p. ej. 2/sqrt(13))."""
    if _numero_cerca(valor, esperado, tol):
        return True
    return _expresion_bi_ok(valor, lambda *_: esperado, [(0.0, 0.0)],
                            tol=1e-7)






def _dim_ok(valor, filas, columnas):
    """Compara una dimensión escrita como 3x2, (3, 2), etc."""
    if not isinstance(valor, str):
        try:
            valores = [int(v) for v in valor]
        except (TypeError, ValueError):
            valores = []
        if len(valores) == 2:
            return valores[0] == filas and valores[1] == columnas
    t = _texto(valor)
    nums = re.findall(r"\d+", t)
    return len(nums) == 2 and int(nums[0]) == filas and int(nums[1]) == columnas


def _forma_matriz(valor):
    """Devuelve las filas numéricas exigiendo una estructura anidada."""
    if hasattr(valor, "tolist"):
        valor = valor.tolist()
    if isinstance(valor, str):
        t = valor.replace("−", "-").replace("–", "-").strip()
        try:
            valor = ast.literal_eval(t)
        except (ValueError, SyntaxError):
            raise ValueError("la matriz debe ser una lista de listas")
    if not isinstance(valor, (list, tuple)) or not valor:
        raise ValueError("falta la estructura de filas")
    filas = []
    for fila in valor:
        if hasattr(fila, "tolist"):
            fila = fila.tolist()
        if not isinstance(fila, (list, tuple)):
            raise ValueError("fila no anidada")
        nums = []
        for x in fila:
            if hasattr(x, "item"):
                x = x.item()
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                raise ValueError("entrada no numérica")
            nums.append(float(x))
        filas.append(nums)
    return filas


def _matriz_ok(valor, esperado, tol=1e-6):
    """Compara valores y exige la misma forma anidada fila×columna."""
    try:
        a = _forma_matriz(valor)
        b = _forma_matriz(esperado)
    except (ValueError, TypeError):
        return False
    if len(a) != len(b):
        return False
    for fa, fb in zip(a, b):
        if len(fa) != len(fb):
            return False
        if any(abs(x - y) > tol for x, y in zip(fa, fb)):
            return False
    return True

def _unidad_montos_ok(valor):
    t = _texto(valor).strip().replace(" ", "").strip(".,;")
    return t in {"milesdears", "milesars", "milars"}


def _unidad_dot_ok(valor):
    if _unidad_negada(valor):
        return False
    t = _texto(valor).replace(" ", "").replace("²", "2")
    con_potencia = "ars" in t and "mil" in t and ("2" in t or "cuadrado" in t)
    con_producto = (t.count("milesdears") == 2
                    and any(s in t for s in ("×", "x", "*")))
    return con_potencia or con_producto




def _adimensional_ok(valor):
    t = _texto(valor).replace(" ", "")
    if "adimensional" in t:
        return "noesadimensional" not in t
    return t in {"sinunidades", "sinunidad", "notieneunidades",
                 "notieneunidad", "1"}


def _unidad_beta1_ok(valor):
    if _unidad_negada(valor):
        return False
    t = _texto(valor).replace(" ", "")
    return ("ars" in t and "mil" in t and "hora" in t
            and ("decena" in t or "10h" in t))




def _vector_ok(valor, esperado, tol=1e-6):
    """Compara una lista/arreglo de una dimensión con la longitud exacta."""
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
        if len(v) != len(esperado):
            return False
        for x, e in zip(v, esperado):
            if isinstance(x, (list, tuple)):
                return False
            if abs(float(x) - float(e)) > tol:
                return False
        return True
    except (TypeError, ValueError):
        return False


def _tipo_ok(valor, esperada):
    t = _texto(valor)
    if esperada == "identificador":
        return "identificador" in t or t in {"id", "codigo"}
    if esperada == "cuantitativa discreta":
        return "cuantitativa" in t and "discreta" in t
    if esperada == "cuantitativa continua":
        return "cuantitativa" in t and "continua" in t
    if esperada == "categorica nominal":
        return "nominal" in t
    if esperada == "categorica ordinal":
        return "ordinal" in t
    return False


def _unidad_uds_ok(valor):
    t = _texto(valor).replace(" ", "")
    t = t.replace("porsucursal", "").replace("/sucursal", "")
    return t in {"unidadesvendidas", "unidades", "unidad", "u"}




def _modas_ok(valor, esperado):
    """Compara el conjunto de modas, sin importar el orden de la lista."""
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = sorted(float(x) for x in valor)
        e = sorted(float(x) for x in esperado)
        if len(v) != len(e):
            return False
        return all(abs(a - b) <= 1e-6 for a, b in zip(v, e))
    except (TypeError, ValueError):
        return False


def _forma_ok(valor):
    t = _texto(valor).strip()
    if re.search(r"\b(?:no|ni|nunca|tampoco)\b", t):
        return False
    if "izquierd" in t:
        return False
    if re.search(r"(?<!a)simetric", t):
        return False
    return "derech" in t or "positiv" in t


def _unidad_reclamos_ok(valor):
    t = re.sub(r"\s+", " ", _texto(valor).strip()).replace(" / ", "/")
    patron = (r"reclamos?(?: (?:mensual(?:es)?|por mes|al mes))?"
              r"(?: por sucursal)?|reclamos?/(?:mes|sucursal)")
    return bool(re.fullmatch(patron, t))


def _clase_modal_ok(valor):
    t = _texto(valor).replace(" ", "").replace("–", "-").replace("—", "-")
    return t in {"20-30", "[20,30)", "20a30", "20hasta30", "20<=x<30",
                 "20≤x<30"}




def _unidad_miles2_ok(valor):
    t = _texto(valor).replace(" ", "").replace("(", "").replace(")", "")
    t = t.replace("²", "2").replace("^", "")
    return t in {"milesdearsalcuadrado", "milesdears2"}


def _unidad_min_ok(valor):
    return _texto(valor).strip() in {"minutos", "minuto", "min", "mins"}


def _unidad_min2_ok(valor):
    t = _texto(valor).replace(" ", "").replace("(", "").replace(")", "")
    t = t.replace("²", "2").replace("^", "")
    return t in {"minutosalcuadrado", "minutos2", "minutoalcuadrado",
                 "mins2", "min2"}


def _unidad_cv_ok(valor):
    t = _texto(valor).strip()
    return t in {"porcentaje", "%", "por ciento", "adimensional"}




def _unidad_horas_puntos_ok(valor):
    t = _texto(valor).replace(" ", "").replace("·", "").replace("*", "")
    t = t.replace("×", "").replace("-", "")
    return t in {"horaspuntos", "horaspunto", "hp", "hpuntos"}


def _unidad_horas_ok(valor):
    return _texto(valor).strip() in {"horas", "hora", "h"}


def _unidad_puntos_ok(valor):
    return _texto(valor).strip() in {"puntos", "punto"}


def _direccion_positiva_ok(valor):
    t = _texto(valor).strip()
    if re.search(r"\b(?:no|ni|nunca|tampoco)\b", t):
        return False
    if "negativ" in t:
        return False
    return "positiv" in t or "directa" in t or "creciente" in t


def _fuerza_fuerte_ok(valor):
    t = _texto(valor).strip()
    if re.search(r"\b(?:no|ni|nunca|tampoco|poco)\b", t):
        return False
    return any(x in t for x in ("fuerte", "alta", "alto", "grande"))







def _unidad_negada(valor):
    """Detecta negaciones en respuestas de unidad (no, ni, nunca, sin)."""
    return bool(re.search(r"\b(?:no|ni|nunca|tampoco|sin)\b", _texto(valor)))

def _unidad_turno_ok(valor, cuadrado=False):
    if _unidad_negada(valor):
        return False
    bruto = str(valor).lower()
    t = _texto(valor)
    sq = ("²" in bruto or "^2" in bruto or "**2" in bruto
          or "al cuadrado" in t)
    return ("devolucion" in t and "turno" in t and sq == cuadrado)


def _unidad_incidencia_hora_ok(valor, cuadrado=False):
    if _unidad_negada(valor):
        return False
    bruto = str(valor).lower()
    t = _texto(valor)
    sq = ("²" in bruto or "^2" in bruto or "**2" in bruto
          or "al cuadrado" in t)
    return ("incidencia" in t and "hora" in t and sq == cuadrado)


def _unidad_reclamo_dia_ok(valor, cuadrado=False):
    if _unidad_negada(valor):
        return False
    bruto = str(valor).lower()
    t = _texto(valor)
    sq = ("²" in bruto or "^2" in bruto or "**2" in bruto
          or "al cuadrado" in t)
    return ("reclamo" in t and "dia" in t and sq == cuadrado)


def _unidad_monetaria_ok(valor):
    if _unidad_negada(valor):
        return False
    t = _texto(valor).lower()
    return "monetari" in t or t.strip() in {"u.m.", "um", "u m"}




def _modelo_ok(valor, esperado):
    t = _texto(valor)
    if re.search(r"\b(?:no|ni|nunca|tampoco|sin)\b", t):
        return False
    return esperado in t











CASO_C = {'0.05': [10.0, 10.95, 11.805, 13.890345, 16.1875548191],
 '0.1': [10.0, 11.9, 13.42, 16.38704, 18.4799452672],
 '0.25': [10.0, 14.75, 17.125, 19.203125, 19.4907226562],
 '0.4': [10.0, 17.6, 19.12, 19.49696, 19.4999990272],
 '0.5': [10.0, 19.5, 19.5, 19.5, 19.5],
 '0.6': [10.0, 21.4, 19.12, 19.50304, 19.4999990272],
 '1': [10.0, 29.0, 10.0, 29.0, 10.0],
 '1.1': [10.0, 30.9, 5.82, 43.13904, -39.3214960128]}

CASO_J = {'0.05': [122.25, 105.1025, 91.213025, 63.468229219, 42.9722930768],
 '0.1': [122.25, 89.76, 68.9664, 41.6905199616, 33.0405116579],
 '0.25': [122.25, 54.5625, 37.640625, 32.0881347656, 32.0000860691],
 '0.4': [122.25, 35.61, 32.1444, 32.0000092416, 32.0],
 '0.5': [122.25, 32.0, 32.0, 32.0, 32.0],
 '0.6': [122.25, 35.61, 32.1444, 32.0000092416, 32.0],
 '1': [122.25, 122.25, 122.25, 122.25, 122.25],
 '1.1': [122.25, 161.96, 219.1424, 590.8042121216, 3491.9683931839]}

PRAC_C = {'0.1': [5.0, 6.7, 8.06, 10.71472, 12.5873194496],
 '0.25': [5.0, 9.25, 11.375, 13.234375, 13.4916992188],
 '0.4': [5.0, 11.8, 13.16, 13.49728, 13.4999991296],
 '0.5': [5.0, 13.5, 13.5, 13.5, 13.5],
 '0.6': [5.0, 15.2, 13.16, 13.50272, 13.4999991296],
 '1': [5.0, 22.0, 5.0, 22.0, 5.0]}

PRAC_J = {'0.1': [79.5, 53.49, 36.8436, 15.0077846784, 8.0829857871],
 '0.25': [79.5, 25.3125, 11.765625, 7.3205566406, 7.250068903],
 '0.4': [79.5, 10.14, 7.3656, 7.2500073984, 7.25],
 '0.5': [79.5, 7.25, 7.25, 7.25, 7.25],
 '0.6': [79.5, 10.14, 7.3656, 7.2500073984, 7.25],
 '1': [79.5, 79.5, 79.5, 79.5, 79.5]}



REGIMENES = ("monotona_convergente", "un_paso", "oscila_amortiguada",
             "oscila_constante", "diverge")


def _regimen_ok(valor, esperado):
    """Normaliza etiquetas de régimen (tildes/mayúsculas/espacios)."""
    if not isinstance(valor, str):
        return False
    t = unicodedata.normalize("NFKD", valor).encode("ascii", "ignore")
    t = t.decode().lower().strip()
    t = re.sub(r"[\s-]+", "_", t).strip("_.")
    if t == "monotona":
        t = "monotona_convergente"
    return t == esperado



CASO_X = [[1.0, 1.0, 5.0],
 [1.0, 2.0, 6.0],
 [1.0, 3.0, 7.0],
 [1.0, 4.0, 6.0],
 [1.0, 5.0, 8.0],
 [1.0, 6.0, 8.0],
 [1.0, 7.0, 9.0],
 [1.0, 8.0, 10.0]]

CASO_XTX = [[8.0, 36.0, 59.0], [36.0, 204.0, 293.0], [59.0, 293.0, 455.0]]

CASO_XTy = [209.8, 1072.7, 1632.9]

CASO_BETA = [9.075636942675205, 2.5635350318471413, 0.7611464968152765]

CASO_YHAT = [15.444904458598728,
 18.769585987261145,
 22.094267515923562,
 23.89665605095543,
 27.982484076433124,
 30.546019108280266,
 33.87070063694268,
 37.1953821656051]

CASO_RES = [0.2550955414012712,
 -0.6695859872611436,
 0.5057324840764394,
 0.10334394904457156,
 -0.18248407643312348,
 0.1539808917197334,
 -0.4707006369426807,
 0.30461783439489665]

PRAC_X = [[1.0, 1.0, 2.0],
 [1.0, 2.0, 3.0],
 [1.0, 3.0, 4.0],
 [1.0, 4.0, 3.0],
 [1.0, 5.0, 5.0],
 [1.0, 6.0, 6.0]]

PRAC_XTX = [[6.0, 21.0, 23.0], [21.0, 91.0, 93.0], [23.0, 93.0, 99.0]]

PRAC_XTy = [113.0, 451.5, 477.9]

PRAC_BETA = [4.320000000000018, 1.4250000000000074, 2.4849999999999888]

PRAC_YHAT = [10.715000000000003,
 14.625,
 18.534999999999997,
 17.475000000000016,
 23.869999999999997,
 27.779999999999994]

PRAC_RES = [0.18499999999999694,
 -0.4250000000000007,
 0.1650000000000027,
 -0.07500000000001705,
 0.43000000000000327,
 -0.27999999999999403]

SING_X = [[1.0, 0.0, 0.0], [1.0, 1.0, 2.0], [1.0, 2.0, 4.0]]

SING_Y = [1.0, 2.0, 3.0]


SING_BETA = [1.0, 0.2, 0.4]
CASO_SIN_COEF = [1.3826997561325496, 2.698393343853104]
CASO_SIN_R2 = 0.9783545741262435



CASO_BETA = [9.075636942674857, 2.56353503184708, 0.7611464968153604]

PRAC_BETA = [4.32, 1.425, 2.485]

CASO_YHAT = [24.6578025477707,
 27.221337579617778,
 25.41894904458606,
 27.98248407643314]

CASO_DELTA = [0.0, 2.5635350318470778, 0.7611464968153605, 3.3246815286624383]

PRAC_YHAT = [18.535, 19.96, 21.02, 22.445]

PRAC_DELTA = [0.0, 1.4250000000000007, 2.4849999999999994, 3.91]

CASO_SIMPLE_X1 = [12.446428571428577, 3.0619047619047612]

CASO_SIMPLE_X2 = [-5.547798742138368, 4.308176100628931]

CASO_CENTRADO = [26.225, 2.5635350318471337, 0.7611464968152881]

CORR_CASO = 0.9518192413604694

CORR_PRAC = 0.9078412990032035


BETA1_ARS = 0.00256353503184708
BETA2_ARS = 0.7611464968153604
BETA0_CENTRADO = 26.225


def verificar_ej1(ns):
    """Ejercicio 1: cambios predichos del caso con la otra x fija."""
    nombres = ["ej1_beta_caso", "ej1_delta_x1_miles", "ej1_delta_x2_miles",
               "ej1_delta_x1_ars", "ej1_delta_x2_ars", "ej1_beta0_caso",
               "ej1_mantiene_x2_fija", "ej1_mantiene_x1_fija"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _vector_ok(ns.get("ej1_beta_caso"), CASO_BETA, tol=1e-3):
        fallas.append("Revisá ej1_beta_caso: (β0, β1, β2).")
    for nombre, esperado, pista in [
        ("ej1_delta_x1_miles", CASO_BETA[1], "β1 en miles ARS"),
        ("ej1_delta_x2_miles", CASO_BETA[2], "β2 en miles ARS"),
        ("ej1_delta_x1_ars", 2563.53503184708, "β1 en ARS"),
        ("ej1_delta_x2_ars", 761.1464968153604, "β2 en ARS"),
        ("ej1_beta0_caso", CASO_BETA[0], "β0 de Cuadra Sur"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre in ["ej1_mantiene_x2_fija", "ej1_mantiene_x1_fija"]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": un coeficiente mantiene "
                          "fija la otra variable en el modelo.")
    if not fallas:
        _reportar(True, "Lo automático está bien: β del caso y cambios "
                        "condicionales en unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: escenarios del caso desde la base."""
    nombres = ["ej2_yhat", "ej2_delta", "ej2_aditivo"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _vector_ok(ns.get("ej2_yhat"), CASO_YHAT, tol=1e-3):
        fallas.append("Revisá ej2_yhat: (4,7),(5,7),(4,8),(5,8).")
    if not _vector_ok(ns.get("ej2_delta"), CASO_DELTA, tol=1e-3):
        fallas.append("Revisá ej2_delta: cambios respecto de la base.")
    if _como_bool(ns.get("ej2_aditivo")) is not True:
        fallas.append("Revisá ej2_aditivo: el cambio conjunto suma los dos.")
    if not fallas:
        _reportar(True, "Lo automático está bien: escenarios y cambios "
                        "predichos del caso.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: coeficientes y escenarios de práctica."""
    nombres = ["ej3_beta_practica", "ej3_yhat", "ej3_delta",
               "ej3_delta_hora", "ej3_delta_practica", "ej3_beta0_practica",
               "ej3_aditivo_practica"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _vector_ok(ns.get("ej3_beta_practica"), PRAC_BETA, tol=1e-3):
        fallas.append("Revisá ej3_beta_practica: (β0, β1, β2).")
    if not _vector_ok(ns.get("ej3_yhat"), PRAC_YHAT, tol=1e-3):
        fallas.append("Revisá ej3_yhat: (3,4),(4,4),(3,5),(4,5).")
    if not _vector_ok(ns.get("ej3_delta"), PRAC_DELTA, tol=1e-3):
        fallas.append("Revisá ej3_delta: cambios de práctica.")
    for nombre, esperado in [("ej3_delta_hora",1.425),
        ("ej3_delta_practica",2.485),("ej3_beta0_practica",4.32)]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": mirá β0, β1 o β2 de práctica.")
    if _como_bool(ns.get("ej3_aditivo_practica")) is not True:
        fallas.append("Revisá ej3_aditivo_practica: ambos cambios suman.")
    if not fallas:
        _reportar(True, "Lo automático está bien: β, escenarios y cambios de "
                        "práctica en unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: comparación, beta0, escala, centrado y límites."""
    nombres = ["ej4_compara_solo_beta", "ej4_requiere_escala_comun",
        "ej4_estandarizado_es_causal", "ej4_beta1_escala_ars",
        "ej4_beta2_escala_ars", "ej4_beta0_centrado_caso",
        "ej4_pendientes_centradas_caso", "ej4_simple_x1_caso",
        "ej4_simple_x2_caso", "ej4_corr_caso", "ej4_corr_practica",
        "ej4_beta1_cambia_al_agregar_x2", "ej4_beta2_cambia_al_agregar_x1",
        "ej4_omitir_variable_puede_sesgar",
        "ej4_multicolinealidad_puede_inestabilizar",
        "ej4_control_fijo_es_causal", "ej4_cambio_predicho_es_observado",
        "ej4_R2_alto_prueba_causalidad", "ej4_es_inferencia",
        "ej4_beta0_extrapolacion", "ej4_centrar_cambia_beta0",
        "ej4_centrar_no_cambia_pendientes", "ej4_cambiar_escala_cambia_beta1",
        "ej4_letra_interpretacion", "ej4_letra_limites",
        "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_beta1_escala_ars", BETA1_ARS, "β1 con x1 en ARS"),
        ("ej4_beta2_escala_ars", BETA2_ARS, "β2 no cambia al reescalar x1"),
        ("ej4_beta0_centrado_caso", BETA0_CENTRADO,
         "β0 al centrar ambos predictores"),
        ("ej4_corr_caso", CORR_CASO, "correlación x1,x2 caso"),
        ("ej4_corr_practica", CORR_PRAC, "correlación x1,x2 práctica"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("ej4_pendientes_centradas_caso",
         CASO_CENTRADO[1:], "pendientes al centrar"),
        ("ej4_simple_x1_caso", CASO_SIMPLE_X1,
         "β0,β1 del modelo simple y~x1"),
        ("ej4_simple_x2_caso", CASO_SIMPLE_X2,
         "β0,β2 del modelo simple y~x2"),
    ]:
        if not _vector_ok(ns.get(nombre), esperado, tol=1e-3):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado in [
        ("ej4_compara_solo_beta", False),
        ("ej4_requiere_escala_comun", True),
        ("ej4_estandarizado_es_causal", False),
        ("ej4_beta1_cambia_al_agregar_x2", True),
        ("ej4_beta2_cambia_al_agregar_x1", True),
        ("ej4_omitir_variable_puede_sesgar", True),
        ("ej4_multicolinealidad_puede_inestabilizar", True),
        ("ej4_control_fijo_es_causal", False),
        ("ej4_cambio_predicho_es_observado", False),
        ("ej4_R2_alto_prueba_causalidad", False),
        ("ej4_es_inferencia", False),
        ("ej4_beta0_extrapolacion", True),
        ("ej4_centrar_cambia_beta0", True),
        ("ej4_centrar_no_cambia_pendientes", True),
        ("ej4_cambiar_escala_cambia_beta1", True),
    ]:
        if _como_bool(ns.get(nombre)) is not esperado:
            fallas.append("Revisá " + nombre + ": interpretación conceptual.")
    if not _letra_ok(ns.get("ej4_letra_interpretacion"), "B"):
        fallas.append("Revisá ej4_letra_interpretacion: unidades, otra x fija, "
                      "β0 extrapolado y comparación con cautela.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "D"):
        fallas.append("Revisá ej4_letra_limites: asociación, no causalidad, "
                      "R², especificación y multicolinealidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: comparación, β0, escala, "
                        "centrado, especificación y límites.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
