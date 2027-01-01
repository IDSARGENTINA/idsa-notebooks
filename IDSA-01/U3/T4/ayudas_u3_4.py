"""Ayudas del notebook U3.4 · Sistemas lineales e inversa con NumPy (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las matrices/vectores se comparan con su forma anidada exacta; las
dimensiones se escriben como "3x2". Las explicaciones escritas no se evalúan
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
    t = re.sub(r"\s+", " ", _texto(valor).strip())
    unidades = (
        r"(?:miles|mil)(?: de)? ars\s*(?:por|/)\s*"
        r"(?:una )?decena de horas?"
    )
    horas = r"(?:miles|mil)(?: de)? ars\s*(?:por|/)\s*10\s*(?:horas?|h)"
    return bool(re.fullmatch("(?:" + unidades + "|" + horas + ")", t))




def _clasif_ok(valor, esperada):
    t = _texto(valor).replace(" ", "")
    if esperada == "infinitas":
        return "infin" in t
    if esperada == "ninguna":
        return any(x in t for x in ("ningun", "sinsolucion", "nosolucion",
                                     "inconsist", "nohaysolucion"))
    return False


def verificar_ej1(ns):
    """Ejercicio 1: sistema 2×2 a mano, determinante e inversa."""
    nombres = ["ej1_x2", "ej1_residual", "ej1_det_A2", "ej1_A2_inv",
               "ej1_inv_ok", "ej1_resid_ok", "ej1_unidad_x2",
               "ej1_dim_x2"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_x2", [[2], [3]], "solución de A₂x=b₂"),
        ("ej1_residual", [[0], [0]], "b₂−A₂x"),
        ("ej1_A2_inv", [[0.2, 0.2], [0.4, -0.6]], "inversa 2×2 de A₂"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _constante_ok(ns.get("ej1_det_A2"), -5.0):
        fallas.append("Revisá ej1_det_A2: det(A₂)=3·(−1)−1·2=−5.")
    if not _dim_ok(ns.get("ej1_dim_x2"), 2, 1):
        fallas.append("Revisá ej1_dim_x2: la solución es un vector 2×1.")
    if not _unidad_montos_ok(ns.get("ej1_unidad_x2")):
        fallas.append("Revisá ej1_unidad_x2: x₂ y b₂ están en miles de ARS.")
    for nombre, pista in [("ej1_inv_ok", "A₂A₂⁻¹ debe ser ≈I₂"),
                          ("ej1_resid_ok", "el residual debe ser ≈0")]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: solución 2×2, residual, "
                        "det, inversa y unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: sistema 3×3 con np.linalg.solve."""
    nombres = ["ej2_x3", "ej2_residual", "ej2_det_A3", "ej2_dim_A3",
               "ej2_dim_b3", "ej2_dim_x3", "ej2_unidad_x3",
               "ej2_resid_ok"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_x3", [[1], [1], [2]], "solución de A₃x=b₃"),
        ("ej2_residual", [[0], [0], [0]], "b₃−A₃x"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _constante_ok(ns.get("ej2_det_A3"), 64.0):
        fallas.append("Revisá ej2_det_A3: det(A₃)=64.")
    for nombre, f, c, pista in [
        ("ej2_dim_A3", 3, 3, "A₃ es 3×3"),
        ("ej2_dim_b3", 3, 1, "b₃ es 3×1"),
        ("ej2_dim_x3", 3, 1, "x₃ es 3×1"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    if not _unidad_montos_ok(ns.get("ej2_unidad_x3")):
        fallas.append("Revisá ej2_unidad_x3: la solución está en miles de ARS.")
    if _como_bool(ns.get("ej2_resid_ok")) is not True:
        fallas.append("Revisá ej2_resid_ok: el residual de solve es ≈0; "
                      "es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: solve 3×3, residual, "
                        "det, dimensiones y unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: rangos, consistencia, singulares y rectangular."""
    nombres = ["ej3_det_S", "ej3_rank_S", "ej3_rank_aug_S_inf",
               "ej3_rank_aug_S_none", "ej3_tipo_S_inf",
               "ej3_tipo_S_none", "ej3_invertible_S", "ej3_dim_R",
               "ej3_rank_R", "ej3_rank_aug_R_inf",
               "ej3_rank_aug_R_none", "ej3_tipo_R_inf",
               "ej3_tipo_R_none", "ej3_R_tiene_det"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej3_det_S", 0.0, "det(S)=0"),
        ("ej3_rank_S", 1.0, "rank(S)=1"),
        ("ej3_rank_aug_S_inf", 1.0, "rank([S|b]) para b=(3,6)"),
        ("ej3_rank_aug_S_none", 2.0, "rank([S|b]) para b=(3,7)"),
        ("ej3_rank_R", 1.0, "rank(R)=1"),
        ("ej3_rank_aug_R_inf", 1.0, "rank([R|b]) para b=(3,6,9)"),
        ("ej3_rank_aug_R_none", 2.0, "rank([R|b]) para b=(3,6,10)"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _dim_ok(ns.get("ej3_dim_R"), 3, 2):
        fallas.append("Revisá ej3_dim_R: R es 3×2.")
    for nombre, esperada in [("ej3_tipo_S_inf", "infinitas"),
                             ("ej3_tipo_S_none", "ninguna"),
                             ("ej3_tipo_R_inf", "infinitas"),
                             ("ej3_tipo_R_none", "ninguna")]:
        if not _clasif_ok(ns.get(nombre), esperada):
            fallas.append("Revisá " + nombre + ": clasificación del sistema.")
    if _como_bool(ns.get("ej3_invertible_S")) is not False:
        fallas.append("Revisá ej3_invertible_S: det(S)=0, no es invertible.")
    if _como_bool(ns.get("ej3_R_tiene_det")) is not False:
        fallas.append("Revisá ej3_R_tiene_det: R es rectangular; no se le "
                      "aplica el determinante.")
    if not fallas:
        _reportar(True, "Lo automático está bien: determinante, rangos, "
                        "clasificaciones y rectangular.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: C casi dependiente, inversa, solve, cond y allclose."""
    nombres = ["ej4_det_C", "ej4_cond_C", "ej4_rank_C",
               "ej4_xC_solve", "ej4_xC_inv", "ej4_solve_inv_close",
               "ej4_C_inv", "ej4_inv_ok", "ej4_residual_C",
               "ej4_resid_ok", "ej4_unidad_cond",
               "ej4_letra_condicion"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _constante_ok(ns.get("ej4_det_C"), 0.0001, tol=1e-8):
        fallas.append("Revisá ej4_det_C: det(C)=0,0001.")
    if not _constante_ok(ns.get("ej4_cond_C"), 40002.000074915224):
        fallas.append("Revisá ej4_cond_C: cond₂(C)≈40002,0001.")
    if not _constante_ok(ns.get("ej4_rank_C"), 2.0):
        fallas.append("Revisá ej4_rank_C: C tiene rango 2.")
    for nombre, esperado, pista in [
        ("ej4_xC_solve", [[1], [1]], "solución con solve"),
        ("ej4_xC_inv", [[1], [1]], "solución con inv"),
        ("ej4_residual_C", [[0], [0]], "bC−Cx"),
        ("ej4_C_inv", [[10001, -10000], [-10000, 10000]], "inversa de C"),
    ]:
        tol = 1e-3 if nombre == "ej4_C_inv" else 1e-6
        if not _matriz_ok(ns.get(nombre), esperado, tol=tol):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, pista in [
        ("ej4_solve_inv_close", "solve e inv coinciden con allclose"),
        ("ej4_inv_ok", "C@C⁻¹≈I₂"),
        ("ej4_resid_ok", "el residual es ≈0 con allclose"),
    ]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es verdadero.")
    if not _adimensional_ok(ns.get("ej4_unidad_cond")):
        fallas.append("Revisá ej4_unidad_cond: cond₂(C) es adimensional.")
    if not _letra_ok(ns.get("ej4_letra_condicion"), "A"):
        fallas.append("Revisá ej4_letra_condicion: C es casi singular; un "
                      "residual chico no garantiza exactitud.")
    if not fallas:
        _reportar(True, "Lo automático está bien: det, cond, rango, "
                        "solve/inv, inversa, residual y allclose.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej5(ns):
    """Ejercicio 5 (integrador): cierre U3.3 con XTXβ=XTy y solve."""
    nombres = ["ej5_beta", "ej5_beta_inv", "ej5_residual_normal",
               "ej5_solve_inv_close", "ej5_unidad_beta0",
               "ej5_unidad_beta1", "ej5_letra_interpretacion",
               "ej5_explicacion_final"]
    if not _pedir_celda(ns, nombres, "5"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej5_beta", [[0.2], [1.7]], "β de XTXβ=XTy"),
        ("ej5_beta_inv", [[0.2], [1.7]], "inv(XTX)@XTy"),
        ("ej5_residual_normal", [[0], [0]], "XTy−XTXβ"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej5_solve_inv_close")) is not True:
        fallas.append("Revisá ej5_solve_inv_close: solve e inv coinciden "
                      "para este cierre; es verdadero.")
    if not _unidad_montos_ok(ns.get("ej5_unidad_beta0")):
        fallas.append("Revisá ej5_unidad_beta0: β₀ está en miles de ARS.")
    if not _unidad_beta1_ok(ns.get("ej5_unidad_beta1")):
        fallas.append("Revisá ej5_unidad_beta1: β₁ está en miles de ARS "
                      "por decena de horas.")
    if not _letra_ok(ns.get("ej5_letra_interpretacion"), "A"):
        fallas.append("Revisá ej5_letra_interpretacion: β₀ es intercepto en "
                      "miles de ARS, β₁ pendiente por decena de horas, "
                      "solve es preferible y no hay causalidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: β del cierre, residual, "
                        "solve/inv, unidades e interpretación.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
