"""Ayudas del notebook U2.2 · Derivadas parciales (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las expresiones se evalúan en algunos puntos con un AST restringido: se aceptan
potencias, productos, cocientes, e^.../exp(...), ln(...)/log(...) y raíces.
Las explicaciones escritas no se evalúan automáticamente.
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


def _fx1(x, y):
    return 2 * x * y**3 + 2 * y + 4


def _fy1(x, y):
    return 3 * x * x * y * y + 2 * x - 6 * y


def _gx1(x, y):
    return 2 * x * math.exp(y) + 1 / (x + y)


def _gy1(x, y):
    return x * x * math.exp(y) + 1 / (x + y)


def verificar_ej1(ns):
    """Ejercicio 1: parciales, dominios y evaluación en (1,2)."""
    nombres = ["f_x", "f_y", "g_x", "g_y", "f_x_1_2", "f_y_1_2",
               "g_x_1_2", "g_y_1_2", "dominio_f", "dominio_g"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _expresion_bi_ok(ns.get("f_x"), _fx1,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 1.0)]):
        fallas.append("Revisá f_x: congelá y; x²y³ → 2xy³, 2xy → 2y "
                      "y 4x → 4; −3y² es constante.")
    if not _expresion_bi_ok(ns.get("f_y"), _fy1,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 1.0)]):
        fallas.append("Revisá f_y: congelá x; x²y³ → 3x²y², 2xy → 2x "
                      "y −3y² → −6y.")
    if not _expresion_bi_ok(ns.get("g_x"), _gx1,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 1.0)]):
        fallas.append("Revisá g_x: usá producto para x²e^y y cadena para "
                      "ln(x+y).")
    if not _expresion_bi_ok(ns.get("g_y"), _gy1,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 1.0)]):
        fallas.append("Revisá g_y: derivá x²e^y y ln(x+y) respecto de y.")
    for nombre, valor, pista in [
        ("f_x_1_2", 24.0, "f_x(1,2)"),
        ("f_y_1_2", 2.0, "f_y(1,2)"),
    ]:
        if not _numero_igual(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _numero_cerca(ns.get("g_x_1_2"), 2 * math.e**2 + 1 / 3, 0.001):
        fallas.append("Revisá g_x_1_2: g_x(1,2)=2e²+1/3≈15,1114.")
    if not _numero_cerca(ns.get("g_y_1_2"), math.e**2 + 1 / 3, 0.001):
        fallas.append("Revisá g_y_1_2: g_y(1,2)=e²+1/3≈7,7224.")
    for campo_expr, campo_num in [
        ("f_x", "f_x_1_2"), ("f_y", "f_y_1_2"),
        ("g_x", "g_x_1_2"), ("g_y", "g_y_1_2"),
    ]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (1, 2)):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (1,2).")
    if not _dominio_R2_ok(ns.get("dominio_f")):
        fallas.append("Revisá dominio_f: f es un polinomio de dos variables; "
                      "su dominio natural es ℝ².")
    if not _dominio_suma_pos_ok(ns.get("dominio_g")):
        fallas.append("Revisá dominio_g: ln(x+y) exige x+y>0.")
    if not fallas:
        _reportar(True, "Lo automático está bien: f_x, f_y, g_x, g_y, sus "
                        "valores en (1,2) y los dos dominios.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _hx2(x, y):
    return y * math.exp(x + y) * (1 + x)


def _hy2(x, y):
    return x * math.exp(x + y) * (1 + y)


def _hxx2(x, y):
    return y * math.exp(x + y) * (x + 2)


def _hyy2(x, y):
    return x * math.exp(x + y) * (y + 2)


def _hxy2(x, y):
    return math.exp(x + y) * (1 + x) * (1 + y)


def verificar_ej2(ns):
    """Ejercicio 2: h=xy e^(x+y), segundas y mixtas."""
    nombres = ["h_x", "h_y", "h_xx", "h_yy", "h_xy", "h_yx",
               "h_xy_1_2", "h_yx_1_2", "iguales_mixtas",
               "explicacion_congelada", "dominio_h"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    pts = [(0.4, 0.6), (1.0, 2.0), (2.0, 1.0)]
    for nombre, esperado, pista in [
        ("h_x", _hx2, "sin olvidar la derivada de x en el producto y en e^{x+y}"),
        ("h_y", _hy2, "con x congelada, derivá el producto respecto de y"),
    ]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado in [("h_xx", _hxx2), ("h_yy", _hyy2)]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": derivá la parcial "
                          "correspondiente otra vez.")
    for nombre in ["h_xy", "h_yx"]:
        if not _expresion_bi_ok(ns.get(nombre), _hxy2, pts):
            fallas.append("Revisá " + nombre + ": usá el orden que pide la "
                          "convención; en h_xy primero x y después y.")
    if not _numero_cerca(ns.get("h_xy_1_2"), 6 * math.e**3, 0.001):
        fallas.append("Revisá h_xy_1_2: h_xy(1,2)=6e³≈120,5132.")
    if not _numero_cerca(ns.get("h_yx_1_2"), 6 * math.e**3, 0.001):
        fallas.append("Revisá h_yx_1_2: h_yx(1,2)=6e³≈120,5132.")
    for campo_expr, campo_num in [("h_xy", "h_xy_1_2"),
                                  ("h_yx", "h_yx_1_2")]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (1, 2)):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (1,2).")
    if _como_bool(ns.get("iguales_mixtas")) is not True:
        fallas.append("Revisá iguales_mixtas: con estas expresiones y "
                      "continuidad, h_xy y h_yx coinciden.")
    if not _dominio_R2_ok(ns.get("dominio_h")):
        fallas.append("Revisá dominio_h: h(x,y)=xy e^{x+y} está definida "
                      "en todo ℝ².")
    if not fallas:
        _reportar(True, "Lo automático está bien: las seis derivadas, los "
                        "valores mixtos en (1,2), la igualdad y el dominio.",
                  "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _cb3(b, d):
    return 8 * b * d + 80


def _cd3(b, d):
    return 4 * b * b + 25 + 30 * math.exp(d / 10)


def verificar_ej3(ns):
    """Ejercicio 3: C_b, C_d, valores, unidades, signo e interpretación."""
    nombres = ["C_b", "C_d", "C_b_5_10", "C_d_5_10", "unidad_C_b",
               "unidad_C_d", "signo_C_b", "signo_C_d",
               "letra_interpretacion", "interpretacion_C", "dominio_C"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _expresion_bi_ok(ns.get("C_b"), _cb3,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 5.0)],
                            nombres=("b", "d")):
        fallas.append("Revisá C_b: congelá d; derivá 4b²d y 80b.")
    if not _expresion_bi_ok(ns.get("C_d"), _cd3,
                            [(0.5, 1.0), (1.0, 2.0), (2.0, 5.0)],
                            nombres=("b", "d")):
        fallas.append("Revisá C_d: congelá b; 300e^{d/10} pide cadena "
                      "y la derivada de d/10 es 1/10.")
    if not _numero_igual(ns.get("C_b_5_10"), 480.0):
        fallas.append("Revisá C_b_5_10: evaluá C_b en (5,10).")
    if not _numero_cerca(ns.get("C_d_5_10"), 206.5485, 0.001):
        fallas.append("Revisá C_d_5_10: es 4·25+25+30e≈206,5485.")
    for campo_expr, campo_num in [("C_b", "C_b_5_10"),
                                  ("C_d", "C_d_5_10")]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (5, 10),
                                          nombres=("b", "d")):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (5,10).")
    if not _unidad_ok2(ns.get("unidad_C_b"), "ARS/bulto"):
        fallas.append("Revisá unidad_C_b: C_b es ARS por bulto.")
    if not _unidad_ok2(ns.get("unidad_C_d"), "ARS/km"):
        fallas.append("Revisá unidad_C_d: C_d es ARS por km.")
    if _signo_positivo(ns.get("signo_C_b")) is not True:
        fallas.append("Revisá signo_C_b: C_b(5,10)=480>0, signo positivo.")
    if _signo_positivo(ns.get("signo_C_d")) is not True:
        fallas.append("Revisá signo_C_d: C_d(5,10)=206,5485>0, signo positivo.")
    if not _letra_ok(ns.get("letra_interpretacion"), "A"):
        fallas.append("Revisá letra_interpretacion: C_b es la tasa con d "
                      "fija y C_d la tasa con b fija.")
    if not _dominio_R2_ok(ns.get("dominio_C")):
        fallas.append("Revisá dominio_C: C está definida en ℝ² (la "
                      "exponencial no impone restricciones).")
    if not fallas:
        _reportar(True, "Lo automático está bien: C_b, C_d, los valores de "
                        "(5,10), las unidades, los signos, la letra y el "
                        "dominio.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _cbb4(b, d):
    return 8 * d


def _cdd4(b, d):
    return 3 * math.exp(d / 10)


def _cbd4(b, d):
    return 8 * b


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): segundas de C, mixtas, orden y Clairaut."""
    nombres = ["C_bb", "C_dd", "C_bd", "C_db", "C_5_10", "C_10_20",
               "C_b_10_20", "C_d_10_20", "C_bb_10_20", "C_dd_10_20",
               "C_bd_10_20", "C_db_10_20", "unidad_C_bb",
               "unidad_C_dd", "unidad_C_bd", "dominio_segundas",
               "letra_convencion", "letra_clairaut",
               "explicacion_clairaut"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    pts = [(0.5, 1.0), (1.0, 2.0), (2.0, 5.0)]
    for nombre, esperado in [("C_bb", _cbb4), ("C_dd", _cdd4),
                             ("C_bd", _cbd4), ("C_db", _cbd4)]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts,
                                nombres=("b", "d")):
            fallas.append("Revisá " + nombre + ": derivá la parcial de "
                          "primer orden que corresponde y congelá la otra.")
    for nombre, valor in [
        ("C_5_10", 2465.4845), ("C_10_20", 11516.7168),
        ("C_b_10_20", 1680.0), ("C_d_10_20", 646.6717),
        ("C_bb_10_20", 160.0), ("C_dd_10_20", 22.1672),
        ("C_bd_10_20", 80.0), ("C_db_10_20", 80.0),
    ]:
        tol = 0.001 if nombre in ("C_d_10_20", "C_dd_10_20") else 1e-6
        if not _numero_cerca(ns.get(nombre), valor, tol):
            fallas.append("Revisá " + nombre + ": evaluá la fórmula en el "
                          "punto completo.")
    for campo_expr, campo_num in [
        ("C_bb", "C_bb_10_20"), ("C_dd", "C_dd_10_20"),
        ("C_bd", "C_bd_10_20"), ("C_db", "C_db_10_20"),
    ]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (10, 20),
                                          nombres=("b", "d")):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (10,20).")
    for nombre, esperado in [
        ("unidad_C_bb", "ARS/bulto²"), ("unidad_C_dd", "ARS/km²"),
        ("unidad_C_bd", "ARS/(bulto·km)"),
    ]:
        if not _unidad_ok2(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": la segunda unidad surge "
                          "de dividir por la unidad de la otra variable.")
    if not _dominio_R2_ok(ns.get("dominio_segundas")):
        fallas.append("Revisá dominio_segundas: C_bb, C_dd, C_bd y C_db "
                      "existen en todo ℝ².")
    if not _letra_ok(ns.get("letra_convencion"), "A"):
        fallas.append("Revisá letra_convencion: C_bd=∂/∂d(C_b).")
    if not _letra_ok(ns.get("letra_clairaut"), "A"):
        fallas.append("Revisá letra_clairaut: Clairaut/Schwarz exige "
                      "continuidad de las mixtas cerca del punto.")
    if not fallas:
        _reportar(True, "Lo automático está bien: C_bb, C_dd, C_bd, C_db, "
                        "los valores de (10,20), unidades, dominio, "
                        "convención y Clairaut.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
