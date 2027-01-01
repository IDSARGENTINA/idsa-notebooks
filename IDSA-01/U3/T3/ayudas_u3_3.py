"""Ayudas del notebook U3.3 · Datos como matriz y ecuación normal (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las matrices se responden como listas de listas o arrays de NumPy; las
dimensiones se escriben como "5x2". Las explicaciones escritas no se evalúan
automáticamente.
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
    t = _texto(valor).replace(" ", "")
    return ("ars" in t and "mil" in t and "hora" in t
            and ("decena" in t or "10h" in t))


def verificar_ej1(ns):
    """Ejercicio 1: matriz de diseño, XᵀX y Xᵀy."""
    nombres = ["ej1_X", "ej1_y", "ej1_XTX", "ej1_XTy", "ej1_dim_X",
               "ej1_dim_y", "ej1_dim_XTX", "ej1_dim_XTy",
               "ej1_XTX_simetrica"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, f, c, pista in [
        ("ej1_dim_X", 5, 2, "X tiene una fila por semana y dos columnas"),
        ("ej1_dim_y", 5, 1, "y es un vector columna de cinco observaciones"),
        ("ej1_dim_XTX", 2, 2, "XᵀX es 2×2"),
        ("ej1_dim_XTy", 2, 1, "Xᵀy es 2×1"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("ej1_X", [[1, 2], [1, 3], [1, 4], [1, 5], [1, 6]],
         "X=[1,x] con x=(2,3,4,5,6)"),
        ("ej1_y", [[4], [5], [7], [8], [11]], "y del CSV"),
        ("ej1_XTX", [[5, 20], [20, 90]], "XᵀX"),
        ("ej1_XTy", [[35], [157]], "Xᵀy"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej1_XTX_simetrica")) is not True:
        fallas.append("Revisá ej1_XTX_simetrica: la entrada (1,2) y la (2,1) "
                      "de XᵀX coinciden; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: diseño, XᵀX, Xᵀy, "
                        "dimensiones y simetría.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: gradiente, ecuación normal, β y unicidad."""
    nombres = ["ej2_beta0", "ej2_beta1", "ej2_det", "ej2_XTX_beta",
               "ej2_solucion_unica", "ej2_unidad_beta0",
               "ej2_unidad_beta1", "ej2_letra_gradiente"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej2_beta0", 0.2, "β₀"),
        ("ej2_beta1", 1.7, "β₁"),
        ("ej2_det", 50.0, "det(XᵀX)=5·90−20²"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _matriz_ok(ns.get("ej2_XTX_beta"), [[35], [157]]):
        fallas.append("Revisá ej2_XTX_beta: XᵀXβ debe dar Xᵀy=(35,157)ᵀ.")
    if _como_bool(ns.get("ej2_solucion_unica")) is not True:
        fallas.append("Revisá ej2_solucion_unica: det(XᵀX)=50≠0; es verdadero.")
    if not _unidad_montos_ok(ns.get("ej2_unidad_beta0")):
        fallas.append("Revisá ej2_unidad_beta0: β₀ está en miles de ARS.")
    if not _unidad_beta1_ok(ns.get("ej2_unidad_beta1")):
        fallas.append("Revisá ej2_unidad_beta1: β₁ está en miles de ARS "
                      "por decena de horas.")
    if not _letra_ok(ns.get("ej2_letra_gradiente"), "A"):
        fallas.append("Revisá ej2_letra_gradiente: el gradiente es "
                      "-2Xᵀy+2XᵀXβ.")
    if not fallas:
        _reportar(True, "Lo automático está bien: gradiente, β, det, "
                        "unicidad y unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: predicciones, residuos, SSE, SST y R²."""
    nombres = ["ej3_pred", "ej3_resid", "ej3_SSE", "ej3_ybar", "ej3_SST",
               "ej3_R2", "ej3_XTe", "ej3_suma_e", "ej3_suma_xe",
               "ej3_dim_pred", "ej3_dim_resid", "ej3_dim_XTe",
               "ej3_unidad_SSE", "ej3_unidad_R2"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_pred", [[3.6], [5.3], [7.0], [8.7], [10.4]], "ŷ=Xβ"),
        ("ej3_resid", [[0.4], [-0.3], [0.0], [-0.7], [0.6]], "e=y−ŷ"),
        ("ej3_XTe", [[0.0], [0.0]], "Xᵀe"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, valor, pista in [
        ("ej3_SSE", 1.1, "SSE=Σe²"),
        ("ej3_ybar", 7.0, "media de y"),
        ("ej3_SST", 30.0, "SST=Σ(y−ȳ)²"),
        ("ej3_R2", 0.9633333333, "R²=1−SSE/SST"),
        ("ej3_suma_e", 0.0, "Σe"),
        ("ej3_suma_xe", 0.0, "Σx e"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, f, c, pista in [
        ("ej3_dim_pred", 5, 1, "ŷ es 5×1"),
        ("ej3_dim_resid", 5, 1, "e es 5×1"),
        ("ej3_dim_XTe", 2, 1, "Xᵀe es 2×1"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    if not _unidad_dot_ok(ns.get("ej3_unidad_SSE")):
        fallas.append("Revisá ej3_unidad_SSE: SSE está en (miles de ARS)².")
    if not _adimensional_ok(ns.get("ej3_unidad_R2")):
        fallas.append("Revisá ej3_unidad_R2: R² es adimensional.")
    if not fallas:
        _reportar(True, "Lo automático está bien: predicciones, residuos, "
                        "SSE, SST, R² y Xᵀe.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: interpretación, extrapolación, diseño dependiente."""
    nombres = ["ej4_pred_x4", "ej4_pred_x7", "ej4_x4_dentro",
               "ej4_x7_extrapola", "ej4_x0_extrapola", "ej4_XTX_dep",
               "ej4_det_dep", "ej4_solucion_unica_dep",
               "ej4_letra_interpretacion", "ej4_letra_limites",
               "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej4_pred_x4", 7.0, "β₀+β₁·4"),
        ("ej4_pred_x7", 12.1, "β₀+β₁·7"),
        ("ej4_det_dep", 0.0, "det(XᵀX) con x constante"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _matriz_ok(ns.get("ej4_XTX_dep"), [[5, 5], [5, 5]]):
        fallas.append("Revisá ej4_XTX_dep: con x=1 constante, XᵀX es "
                      "[[5,5],[5,5]].")
    for nombre, debe, pista in [
        ("ej4_x4_dentro", True, "x=4 está entre 2 y 6"),
        ("ej4_x7_extrapola", True, "x=7 está fuera de 2–6"),
        ("ej4_x0_extrapola", True, "x=0 está fuera de 2–6"),
        ("ej4_solucion_unica_dep", False, "XᵀX singular no da β único"),
    ]:
        if _como_bool(ns.get(nombre)) is not debe:
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    if not _letra_ok(ns.get("ej4_letra_interpretacion"), "A"):
        fallas.append("Revisá ej4_letra_interpretacion: β₁ es aumento medio "
                      "en el rango, β₀ es predicción en x=0 fuera de rango y "
                      "R² es descriptivo.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "A"):
        fallas.append("Revisá ej4_letra_limites: x=7 es extrapolación, x "
                      "constante deja β sin identificar y R² no prueba "
                      "causalidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: predicciones, "
                        "extrapolación, dependencia y letras.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
