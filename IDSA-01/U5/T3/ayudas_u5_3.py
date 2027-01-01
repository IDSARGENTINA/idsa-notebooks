"""Ayudas del notebook U5.3 · Binomial, Poisson y normal (IDSA-01).

Verificadores de condiciones de modelo, probabilidades binomiales, de Poisson,
normal estandarizada, CDF, regla 68–95–99,7, E/Var/DE, elección de modelo y
límites. Cada verificación orienta y con IDSA_VALIDAR=1 falla si la respuesta
no es correcta. El marcador ___ queda definido para que una celda sin
completar no corte. Las explicaciones no se evalúan automáticamente.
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


def verificar_ej1(ns):
    """Ejercicio 1: binomial de la práctica n=15, p=0,20."""
    nombres = ["ej1_n", "ej1_p", "ej1_comb_15_3", "ej1_E", "ej1_var",
               "ej1_de", "ej1_P0", "ej1_P3", "ej1_P_le2", "ej1_P_ge3"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 15.0, "n=15 ensayos"),
        ("ej1_p", 0.2, "p=0,20"),
        ("ej1_comb_15_3", 455.0, "C(15,3)=15!/(3!12!)"),
        ("ej1_E", 3.0, "np=15·0,20"),
        ("ej1_var", 2.4, "np(1−p)=15·0,20·0,80"),
        ("ej1_de", 1.5491933385, "√2,4"),
        ("ej1_P0", 0.0351843721, "0,80^15"),
        ("ej1_P3", 0.2501388953, "C(15,3)·0,20³·0,80¹²"),
        ("ej1_P_le2", 0.3980232093, "P0+P1+P2"),
        ("ej1_P_ge3", 0.6019767907, "1−P(X≤2)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: n, p, combinación, E, "
                        "Var, DE, P0, P3 y cola del binomial de práctica.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: Poisson de la práctica, lambda=1,5."""
    nombres = ["ej2_lambda", "ej2_E", "ej2_var", "ej2_de", "ej2_P0",
               "ej2_P1", "ej2_P2", "ej2_P_le2", "ej2_P_ge3"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_lambda", 1.5, "λ=1,5 reclamos/día"),
        ("ej2_E", 1.5, "E[Y]=λ"),
        ("ej2_var", 1.5, "Var(Y)=λ"),
        ("ej2_de", 1.2247448714, "√1,5"),
        ("ej2_P0", 0.2231301601, "e^(−1,5)·1,5⁰/0!"),
        ("ej2_P1", 0.3346952402, "e^(−1,5)·1,5¹/1!"),
        ("ej2_P2", 0.2510214302, "e^(−1,5)·1,5²/2!"),
        ("ej2_P_le2", 0.8088468305, "P0+P1+P2"),
        ("ej2_P_ge3", 0.1911531695, "1−P(Y≤2)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: λ, E=Var, DE, PMF y "
                        "cola del Poisson de práctica.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: normal de la práctica N(100,15), z, CDF y regla empírica."""
    nombres = ["ej3_mu", "ej3_sigma", "ej3_var", "ej3_de", "ej3_z85",
               "ej3_z130", "ej3_P_le100", "ej3_P_le130", "ej3_P_85_115",
               "ej3_P_gt130", "ej3_P_70_130", "ej3_P_55_145",
               "ej3_P_exacto_100"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_mu", 100.0, "μ=100 puntos"),
        ("ej3_sigma", 15.0, "σ=15 puntos"),
        ("ej3_var", 225.0, "σ²=225"),
        ("ej3_de", 15.0, "DE=σ=15"),
        ("ej3_z85", -1.0, "(85−100)/15"),
        ("ej3_z130", 2.0, "(130−100)/15"),
        ("ej3_P_le100", 0.5, "simetría: P(Z≤0)=0,50"),
        ("ej3_P_le130", 0.9772498681, "P(Z≤2)"),
        ("ej3_P_85_115", 0.6826894921, "P(−1≤Z≤1)"),
        ("ej3_P_gt130", 0.0227501319, "1−P(Z≤2)"),
        ("ej3_P_70_130", 0.9544997361, "P(−2≤Z≤2)"),
        ("ej3_P_55_145", 0.9973002039, "P(−3≤Z≤3)"),
        ("ej3_P_exacto_100", 0.0, "variable continua: P(X=x)=0"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: μ, σ, Var, DE, z, CDF, "
                        "cola y regla 68–95–99,7 de la normal de práctica.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): caso con tres modelos, decisión y límites."""
    nombres = ["ej4_modelo_a", "ej4_modelo_b", "ej4_modelo_c",
               "ej4_bin_n", "ej4_bin_p", "ej4_bin_comb_20_2", "ej4_bin_E",
               "ej4_bin_var", "ej4_bin_de", "ej4_bin_P0", "ej4_bin_P1",
               "ej4_bin_P2", "ej4_bin_P3", "ej4_bin_P_le2", "ej4_bin_P_ge3",
               "ej4_pois_lambda", "ej4_pois_E", "ej4_pois_var", "ej4_pois_de",
               "ej4_pois_P0", "ej4_pois_P1", "ej4_pois_P2", "ej4_pois_P_le2",
               "ej4_pois_P_ge3", "ej4_norm_mu", "ej4_norm_sigma",
               "ej4_norm_var", "ej4_norm_de", "ej4_norm_z30",
               "ej4_norm_z130", "ej4_norm_P_le30", "ej4_norm_P_20_30",
               "ej4_norm_P_gt30", "ej4_norm_P_within2", "ej4_letra_modelo",
               "ej4_letra_limites", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_modelo_a", "binomial", "éxitos en n=20 fijo"),
        ("ej4_modelo_b", "poisson", "conteo de llamadas por hora"),
        ("ej4_modelo_c", "normal", "tiempo continuo modelado en campana"),
    ]:
        if not _modelo_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + esperado + ".")
    for nombre, esperado, pista in [
        ("ej4_bin_n", 20.0, "n=20 ensayos"),
        ("ej4_bin_p", 0.15, "p=0,15"),
        ("ej4_bin_comb_20_2", 190.0, "C(20,2)=190"),
        ("ej4_bin_E", 3.0, "np=20·0,15"),
        ("ej4_bin_var", 2.55, "np(1−p)=20·0,15·0,85"),
        ("ej4_bin_de", 1.5968719423, "√2,55"),
        ("ej4_bin_P0", 0.0387595311, "0,85^20"),
        ("ej4_bin_P1", 0.1367983450, "C(20,1)·0,15·0,85¹⁹"),
        ("ej4_bin_P2", 0.2293384019, "C(20,2)·0,15²·0,85¹⁸"),
        ("ej4_bin_P3", 0.2428288961, "C(20,3)·0,15³·0,85¹⁷"),
        ("ej4_bin_P_le2", 0.4048962780, "P0+P1+P2"),
        ("ej4_bin_P_ge3", 0.5951037220, "1−P(X≤2)"),
        ("ej4_pois_lambda", 2.4, "λ=2,4 llamadas/hora"),
        ("ej4_pois_E", 2.4, "E=λ"),
        ("ej4_pois_var", 2.4, "Var=λ"),
        ("ej4_pois_de", 1.5491933385, "√2,4"),
        ("ej4_pois_P0", 0.0907179533, "e^(−2,4)"),
        ("ej4_pois_P1", 0.2177230879, "e^(−2,4)·2,4"),
        ("ej4_pois_P2", 0.2612677055, "e^(−2,4)·2,4²/2"),
        ("ej4_pois_P_le2", 0.5697087467, "P0+P1+P2"),
        ("ej4_pois_P_ge3", 0.4302912533, "1−P(Y≤2)"),
        ("ej4_norm_mu", 25.0, "μ=25 minutos"),
        ("ej4_norm_sigma", 5.0, "σ=5 minutos"),
        ("ej4_norm_var", 25.0, "σ²=25"),
        ("ej4_norm_de", 5.0, "DE=σ=5"),
        ("ej4_norm_z30", 1.0, "(30−25)/5"),
        ("ej4_norm_z130", 21.0, "(130−25)/5; no es z de la práctica"),
        ("ej4_norm_P_le30", 0.8413447461, "P(Z≤1)"),
        ("ej4_norm_P_20_30", 0.6826894921, "P(−1≤Z≤1)"),
        ("ej4_norm_P_gt30", 0.1586552539, "1−P(Z≤1)"),
        ("ej4_norm_P_within2", 0.9544997361, "P(−2≤Z≤2)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _letra_ok(ns.get("ej4_letra_modelo"), "A"):
        fallas.append("Revisá ej4_letra_modelo: cada proceso pide su modelo; "
                      "se declaran supuestos y unidades.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "A"):
        fallas.append("Revisá ej4_letra_limites: el modelo no se prueba ni "
                      "garantiza una observación; no se extrapola ni causaliza.")
    if not fallas:
        _reportar(True, "Lo automático está bien: modelo por proceso, caso "
                        "binomial/Poisson/normal, z, CDF y límites.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
