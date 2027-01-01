"""Ayudas del notebook U2.4 · Gradiente descendente hecho a mano (IDSA-01).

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


def _unidad_puntos_millon_ok(valor):
    t = _texto(valor).replace(" ", "").replace("por", "/")
    return "puntos" in t and "millon" in t and "ars" in t




def _eta_expresion_ok(valor, esperado):
    """Evalúa una expresión en la variable eta."""
    return _expresion_bi_ok(valor, esperado,
                            [(0.05,), (0.1,), (0.2,)],
                            nombres=("eta",))


def _unidad_eta_ok(valor):
    t = _texto(valor).replace(" ", "").replace("por", "/")
    return "1/" in t and "miles" in t and "ars" in t


def verificar_ej1(ns):
    """Ejercicio 1: dos iteraciones manuales de f."""
    nombres = ["ej1_fx", "ej1_fy", "ej1_gx0", "ej1_gy0",
               "ej1_x1", "ej1_y1", "ej1_f1", "ej1_gx1", "ej1_gy1",
               "ej1_x2", "ej1_y2", "ej1_f2"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    pts = [(0.0, 0.0), (0.6, -0.4), (1.0, 2.0)]
    for nombre, esperado, pista in [
        ("ej1_fx", lambda x, y: 6 * (x - 1), "congelá y y derivá 3(x−1)²"),
        ("ej1_fy", lambda x, y: 2 * (y + 2), "congelá x y derivá (y+2)²"),
    ]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, valor, pista in [
        ("ej1_gx0", -6.0, "∇f(0,0)"),
        ("ej1_gy0", 4.0, "∇f(0,0)"),
        ("ej1_x1", 0.6, "x1"), ("ej1_y1", -0.4, "y1"),
        ("ej1_f1", 3.04, "f(0,6;−0,4)"),
        ("ej1_gx1", -2.4, "f_x(x1,y1)"),
        ("ej1_gy1", 3.2, "f_y(x1,y1)"),
        ("ej1_x2", 0.84, "x2"), ("ej1_y2", -0.72, "y2"),
        ("ej1_f2", 1.7152, "f(x2,y2)"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for campo_expr, campo_num, punto in [
        ("ej1_fx", "ej1_gx0", (0, 0)),
        ("ej1_fy", "ej1_gy0", (0, 0)),
        ("ej1_fx", "ej1_gx1", (0.6, -0.4)),
        ("ej1_fy", "ej1_gy1", (0.6, -0.4)),
    ]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), punto):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en el punto.")
    if not fallas:
        _reportar(True, "Lo automático está bien: ∇f, los gradientes de "
                        "k=0 y k=1, las dos iteraciones y los valores de f.",
                  "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: tabla de cuatro iteraciones de g con η=0,05."""
    nombres = ["ej2_gx0", "ej2_gy0"]
    for k in range(1, 5):
        nombres += ["ej2_x%d" % k, "ej2_y%d" % k, "ej2_f%d" % k,
                    "ej2_gx%d" % k, "ej2_gy%d" % k]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _constante_ok(ns.get("ej2_gx0"), -4.0):
        fallas.append("Revisá ej2_gx0: ∇g(0,0)=⟨−4,−8⟩.")
    if not _constante_ok(ns.get("ej2_gy0"), -8.0):
        fallas.append("Revisá ej2_gy0: ∇g(0,0)=⟨−4,−8⟩.")
    filas = [
        (1, 0.2, 0.4, 4.68, -3.6, -4.8),
        (2, 0.38, 0.64, 3.1428, -3.24, -2.88),
        (3, 0.542, 0.784, 2.312388, -2.916, -1.728),
        (4, 0.6878, 0.8704, 1.78905348, -2.6244, -1.0368),
    ]
    for k, x, y, f, gx, gy in filas:
        for nombre, valor in [
            ("ej2_x%d" % k, x), ("ej2_y%d" % k, y),
            ("ej2_f%d" % k, f), ("ej2_gx%d" % k, gx),
            ("ej2_gy%d" % k, gy),
        ]:
            if not _constante_ok(ns.get(nombre), valor):
                fallas.append("Revisá " + nombre + ": usá el gradiente de k="
                              + str(k - 1) + " para ambas coordenadas y "
                              "evaluá g en el punto nuevo.")
    if not fallas:
        _reportar(True, "Lo automático está bien: la tabla de k=1 a 4, "
                        "con x, y, g, g_x y g_y, y el ∇g inicial.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: recurrencias, umbral, unidades y parada."""
    nombres = ["factor_x", "factor_y", "umbral_eta", "unidad_eta",
               "factor_x_eta01", "factor_y_eta01", "factor_x_eta04",
               "factor_y_eta04", "eta_diverge", "letra_parada",
               "explicacion_eta"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _eta_expresion_ok(ns.get("factor_x"), lambda eta: 1 - 2 * eta):
        fallas.append("Revisá factor_x: el error e_x=x−5 se multiplica por "
                      "1−2η.")
    if not _eta_expresion_ok(ns.get("factor_y"), lambda eta: 1 - 6 * eta):
        fallas.append("Revisá factor_y: el error e_y=y−2 se multiplica por "
                      "1−6η.")
    if not _constante_ok(ns.get("umbral_eta"), 1 / 3):
        fallas.append("Revisá umbral_eta: el extremo superior del intervalo "
                      "es 1/3.")
    if not _unidad_eta_ok(ns.get("unidad_eta")):
        fallas.append("Revisá unidad_eta: con x,y adimensionales y J en "
                      "miles de ARS, η se mide en 1/(miles de ARS).")
    for nombre, valor, pista in [
        ("factor_x_eta01", 0.8, "1−2·0,1"),
        ("factor_y_eta01", 0.4, "1−6·0,1"),
        ("factor_x_eta04", 0.2, "1−2·0,4"),
        ("factor_y_eta04", -1.4, "1−6·0,4 (signed)"),
        ("eta_diverge", 0.4, "la tasa cuyo |1−6η|>1"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _letra_ok(ns.get("letra_parada"), "B"):
        fallas.append("Revisá letra_parada: conviene fijar un máximo de "
                      "iteraciones y mirar también ‖∇J_k‖; aplicar solo "
                      "|ΔJ| puede engañar.")
    if not fallas:
        _reportar(True, "Lo automático está bien: las recurrencias, el "
                        "umbral, la unidad de η, los factores, la tasa "
                        "divergente y la letra de parada.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): tabla del caso, normas y decisión."""
    nombres = ["j_inicial", "minimo_x", "minimo_y",
               "j_k1_eta01", "j_k2_eta01", "j_k4_eta01",
               "y_k2_eta04", "y_k3_eta04", "j_k4_eta04", "j_k4_eta002",
               "norma_inicial", "norma_k4_eta01", "norma_k4_eta04",
               "norma_k4_eta002", "eta_recomendada", "letra_comparacion",
               "criterio_parada", "explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("j_inicial", 37.0, "J(0,0)"),
        ("minimo_x", 5.0, "coordenada x del mínimo"),
        ("minimo_y", 2.0, "coordenada y del mínimo"),
        ("j_k1_eta01", 17.92, "J en k=1, η=0,1"),
        ("j_k2_eta01", 10.5472, "J en k=2, η=0,1"),
        ("j_k4_eta01", 4.20216832, "J en k=4, η=0,1"),
        ("y_k2_eta04", -1.92, "y₂ con η=0,4"),
        ("y_k3_eta04", 7.488, "y₃ con η=0,4"),
        ("j_k4_eta04", 177.09475072, "J en k=4, η=0,4"),
        ("j_k4_eta002", 22.35035377, "J en k=4, η=0,02"),
        ("norma_inicial", 15.6204993518, "‖∇J(0,0)‖"),
        ("norma_k4_eta01", 4.1075038454, "‖∇J₄‖ con η=0,1"),
        ("norma_k4_eta04", 46.0992027766, "‖∇J₄‖ con η=0,4"),
        ("norma_k4_eta002", 11.1322203298, "‖∇J₄‖ con η=0,02"),
        ("eta_recomendada", 0.1, "la que más reduce J sin divergir en 4 pasos"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _letra_ok(ns.get("letra_comparacion"), "D"):
        fallas.append("Revisá letra_comparacion: η=0,1 reduce J y la norma; "
                      "η=0,4 diverge en y; η=0,02 baja lento.")
    if not fallas:
        _reportar(True, "Lo automático está bien: la tabla del caso, las "
                        "normas, la eta recomendada y la clasificación.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
