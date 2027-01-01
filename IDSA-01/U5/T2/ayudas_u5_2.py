"""Ayudas del notebook U5.2 · Variable aleatoria, esperanza y varianza (IDSA-01).

Verificadores de PMF/CDF, E[X], E[X²], varianza, desviación estándar,
transformaciones lineales, suma de variables independientes, Bernoulli,
riesgo y decisión. Cada verificación orienta y con IDSA_VALIDAR=1 falla si la
respuesta no es correcta. El marcador ___ queda definido para que una celda
sin completar no corte. Las explicaciones no se evalúan automáticamente.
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


def verificar_ej1(ns):
    """Ejercicio 1: PMF, CDF y E[X] del modelo propio Z."""
    nombres = ["ej1_suma_p", "ej1_E", "ej1_E2", "ej1_cdf", "ej1_p_le1",
               "ej1_p_ge2", "ej1_moda", "ej1_unidad_E", "ej1_unidad_E2"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_suma_p", 1.0, "suma de p: 0,20+0,40+0,30+0,10"),
        ("ej1_E", 1.3, "Σx·p(x)"),
        ("ej1_E2", 2.5, "Σx²·p(x)"),
        ("ej1_p_le1", 0.6, "F(1)=0,20+0,40"),
        ("ej1_p_ge2", 0.4, "1−F(1)=0,30+0,10"),
        ("ej1_moda", 1.0, "el p(x) mayor es 0,40 en x=1"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej1_cdf"), [0.2, 0.6, 0.9, 1.0], tol=1e-3):
        fallas.append("Revisá ej1_cdf: F(0)=0,20; F(1)=0,60; F(2)=0,90; F(3)=1.")
    if not _unidad_turno_ok(ns.get("ej1_unidad_E")):
        fallas.append("Revisá ej1_unidad_E: devoluciones por turno.")
    if not _unidad_turno_ok(ns.get("ej1_unidad_E2"), cuadrado=True):
        fallas.append("Revisá ej1_unidad_E2: (devoluciones por turno)².")
    if not fallas:
        _reportar(True, "Lo automático está bien: suma de p, CDF, E, E[X²], "
                        "moda y unidades del modelo Z.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: Var, DE y comparación Z/W con la misma E."""
    nombres = ["ej2_E_W", "ej2_E2_W", "ej2_var_Z", "ej2_de_Z",
               "ej2_var_W", "ej2_de_W", "ej2_cdf_W", "ej2_mayor_DE",
               "ej2_misma_media", "ej2_p_Z_ge3", "ej2_p_W_ge3",
               "ej2_unidad_var_Z", "ej2_unidad_de_Z"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_E_W", 1.3, "1·0,70+2·0,30"),
        ("ej2_E2_W", 1.9, "1²·0,70+2²·0,30"),
        ("ej2_var_Z", 0.81, "E[Z²]−μ²=2,5−1,69"),
        ("ej2_de_Z", 0.9, "√0,81"),
        ("ej2_var_W", 0.21, "1,9−1,69"),
        ("ej2_de_W", 0.4582575695, "√0,21"),
        ("ej2_p_Z_ge3", 0.1, "Z=3 con p=0,10"),
        ("ej2_p_W_ge3", 0.0, "W solo toma 1 y 2"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej2_cdf_W"), [0.7, 1.0], tol=1e-3):
        fallas.append("Revisá ej2_cdf_W: F(1)=0,70; F(2)=1.")
    if not _letra_ok(ns.get("ej2_mayor_DE"), "Z"):
        fallas.append("Revisá ej2_mayor_DE: Z tiene DE=0,9 frente a 0,4583 de W.")
    if _como_bool(ns.get("ej2_misma_media")) is not True:
        fallas.append("Revisá ej2_misma_media: ambas E son 1,3; es verdadero.")
    if not _unidad_turno_ok(ns.get("ej2_unidad_var_Z"), cuadrado=True):
        fallas.append("Revisá ej2_unidad_var_Z: (devoluciones por turno)².")
    if not _unidad_turno_ok(ns.get("ej2_unidad_de_Z")):
        fallas.append("Revisá ej2_unidad_de_Z: devoluciones por turno.")
    if not fallas:
        _reportar(True, "Lo automático está bien: varianza, DE, CDF de W, "
                        "misma media y comparación de riesgo.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: caso X, transformación C, suma independiente y Bernoulli."""
    nombres = ["ej3_suma_p", "ej3_E_X", "ej3_E2_X", "ej3_var_X",
               "ej3_de_X", "ej3_cdf", "ej3_p_le1", "ej3_p_ge3",
               "ej3_E_costo", "ej3_var_costo", "ej3_de_costo",
               "ej3_E_2h", "ej3_var_2h", "ej3_de_2h", "ej3_bernoulli_E",
               "ej3_bernoulli_var", "ej3_bernoulli_de", "ej3_unidad_var_X",
               "ej3_unidad_de_costo", "ej3_unidad_de_X"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_suma_p", 1.0, "suma de p: 0,30+0,25+0,20+0,15+0,07+0,03"),
        ("ej3_E_X", 1.53, "Σx·p(x)"),
        ("ej3_E2_X", 4.27, "Σx²·p(x)"),
        ("ej3_var_X", 1.9291, "E[X²]−E[X]²=4,27−1,53²"),
        ("ej3_de_X", 1.3889204441, "√1,9291"),
        ("ej3_p_le1", 0.55, "F(1)=0,30+0,25"),
        ("ej3_p_ge3", 0.25, "1−F(2)=0,15+0,07+0,03"),
        ("ej3_E_costo", 242.4, "120+80·1,53"),
        ("ej3_var_costo", 12346.24, "80²·1,9291"),
        ("ej3_de_costo", 111.1136355269, "√12.346,24"),
        ("ej3_E_2h", 3.06, "1,53+1,53"),
        ("ej3_var_2h", 3.8582, "1,9291+1,9291"),
        ("ej3_de_2h", 1.9642301291, "√3,8582"),
        ("ej3_bernoulli_E", 0.2, "p=0,20"),
        ("ej3_bernoulli_var", 0.16, "p(1−p)=0,20·0,80"),
        ("ej3_bernoulli_de", 0.4, "√0,16"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej3_cdf"),
                      [0.3, 0.55, 0.75, 0.9, 0.97, 1.0], tol=1e-3):
        fallas.append("Revisá ej3_cdf: F(0)=0,30; F(1)=0,55; F(2)=0,75; "
                      "F(3)=0,90; F(4)=0,97; F(5)=1.")
    if not _unidad_incidencia_hora_ok(ns.get("ej3_unidad_var_X"), cuadrado=True):
        fallas.append("Revisá ej3_unidad_var_X: (incidencias/hora)².")
    if not _unidad_incidencia_hora_ok(ns.get("ej3_unidad_de_X")):
        fallas.append("Revisá ej3_unidad_de_X: incidencias/hora.")
    if not _unidad_monetaria_ok(ns.get("ej3_unidad_de_costo")):
        fallas.append("Revisá ej3_unidad_de_costo: unidad monetaria.")
    if not fallas:
        _reportar(True, "Lo automático está bien: CDF, E, E[X²], varianza, "
                        "DE, C, suma independiente, Bernoulli y unidades de X.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): práctica de reclamos y decisión de riesgo."""
    nombres = ["ej4_suma_p", "ej4_E", "ej4_E2", "ej4_var", "ej4_de",
               "ej4_cdf", "ej4_p_le2", "ej4_p_ge4", "ej4_unidad_E",
               "ej4_unidad_var", "ej4_unidad_de", "ej4_de_comparable",
               "ej4_menor_riesgo", "ej4_letra_riesgo",
               "ej4_letra_esperanza", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_suma_p", 1.0, "suma de p de reclamos/día"),
        ("ej4_E", 2.85, "Σx·p(x)"),
        ("ej4_E2", 9.55, "Σx²·p(x)"),
        ("ej4_var", 1.4275, "E[X²]−E[X]²"),
        ("ej4_de", 1.1947803145, "√1,4275"),
        ("ej4_p_le2", 0.4, "F(2)=0,15+0,25"),
        ("ej4_p_ge4", 0.3, "1−F(3)=0,20+0,10"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej4_cdf"),
                      [0.15, 0.4, 0.7, 0.9, 1.0], tol=1e-3):
        fallas.append("Revisá ej4_cdf: F(1)=0,15; F(2)=0,40; F(3)=0,70; "
                      "F(4)=0,90; F(5)=1.")
    if not _unidad_reclamo_dia_ok(ns.get("ej4_unidad_E")):
        fallas.append("Revisá ej4_unidad_E: reclamos/día.")
    if not _unidad_reclamo_dia_ok(ns.get("ej4_unidad_var"), cuadrado=True):
        fallas.append("Revisá ej4_unidad_var: (reclamos/día)².")
    if not _unidad_reclamo_dia_ok(ns.get("ej4_unidad_de")):
        fallas.append("Revisá ej4_unidad_de: reclamos/día.")
    if _como_bool(ns.get("ej4_de_comparable")) is not False:
        fallas.append("Revisá ej4_de_comparable: las DE tienen unidades "
                      "distintas (reclamos/día vs incidencias/hora); falso.")
    if not _letra_ok(ns.get("ej4_menor_riesgo"), "W"):
        fallas.append("Revisá ej4_menor_riesgo: W tiene menor DE y P(W≥3)=0.")
    if not _letra_ok(ns.get("ej4_letra_riesgo"), "A"):
        fallas.append("Revisá ej4_letra_riesgo: misma E no implica igual "
                      "riesgo; W tiene menor dispersión.")
    if not _letra_ok(ns.get("ej4_letra_esperanza"), "A"):
        fallas.append("Revisá ej4_letra_esperanza: E no es certeza, la DE "
                      "cuantifica riesgo y no se afirma causalidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: práctica, CDF, unidades, "
                        "comparación de riesgo y límites.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
