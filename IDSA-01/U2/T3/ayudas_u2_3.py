"""Ayudas del notebook U2.3 · Gradiente y dirección de máximo crecimiento (IDSA-01).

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




def _constante_ok(valor, esperado, tol=1e-3):
    """Acepta un número o una expresión constante (p. ej. 2/sqrt(13))."""
    if _numero_cerca(valor, esperado, tol):
        return True
    return _expresion_bi_ok(valor, lambda *_: esperado, [(0.0, 0.0)],
                            tol=1e-7)


def _unidad_puntos_millon_ok(valor):
    t = _texto(valor).replace(" ", "").replace("por", "/")
    return "puntos" in t and "millon" in t and "ars" in t


def _gx1(x, y):
    return 2 * x - 4 * y + 2


def _gy1(x, y):
    return 6 * y - 4 * x + 5


def verificar_ej1(ns):
    """Ejercicio 1: gradiente, norma, dirección unitaria y control."""
    nombres = ["g_x", "g_y", "g_x_2_1", "g_y_2_1", "norma_grad_g",
               "u_g_x", "u_g_y", "control_g", "dominio_g"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    pts = [(0.4, 0.7), (1.0, 2.0), (2.0, 1.0)]
    for nombre, esperado, pista in [
        ("g_x", _gx1, "congelá y; derivá x², −4xy y 2x"),
        ("g_y", _gy1, "congelá x; derivá 3y², −4xy y 5y"),
    ]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("g_x_2_1", 2.0, "g_x(2,1)"),
        ("g_y_2_1", 3.0, "g_y(2,1)"),
        ("norma_grad_g", math.sqrt(13), "√(2²+3²)=√13"),
        ("u_g_x", 2 / math.sqrt(13), "g_x(2,1)/‖∇g(2,1)‖"),
        ("u_g_y", 3 / math.sqrt(13), "g_y(2,1)/‖∇g(2,1)‖"),
        ("control_g", 3.606089737, "el cociente [g(2+hu*,1+hu*)−g(2,1)]/h con h=0,001; ≈3,6061"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for campo_expr, campo_num in [("g_x", "g_x_2_1"), ("g_y", "g_y_2_1")]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (2, 1)):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (2,1).")
    if not _dominio_R2_ok(ns.get("dominio_g")):
        fallas.append("Revisá dominio_g: g es un polinomio en dos variables; "
                      "su dominio natural es ℝ².")
    if not fallas:
        _reportar(True, "Lo automático está bien: ∇g(2,1), su norma, la "
                        "dirección unitaria, el cociente de control y el dominio.",
                  "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _hx2(x, y):
    return 2 * x + y


def _hy2(x, y):
    return x + 4 * y


def verificar_ej2(ns):
    """Ejercicio 2: derivadas direccionales y normalización de una dirección."""
    nombres = ["h_x", "h_y", "h_x_1_2", "h_y_1_2", "D_h_e1",
               "D_h_diag", "norma_3_4", "u_3_4_x", "u_3_4_y",
               "D_h_3_4", "v_3_4_unitaria", "dominio_h"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    pts = [(0.3, 0.4), (1.0, 2.0), (2.0, 1.0)]
    for nombre, esperado, pista in [
        ("h_x", _hx2, "congelá y; derivá x² y xy"),
        ("h_y", _hy2, "congelá x; derivá xy y 2y²"),
    ]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("h_x_1_2", 4.0, "h_x(1,2)"),
        ("h_y_1_2", 9.0, "h_y(1,2)"),
        ("D_h_e1", 4.0, "∇h(1,2)·⟨1,0⟩; es h_x(1,2)"),
        ("D_h_diag", 13 / math.sqrt(2), "∇h(1,2)·⟨1,1⟩/√2 = 13/√2"),
        ("norma_3_4", 5.0, "‖⟨3,4⟩‖=5"),
        ("u_3_4_x", 0.6, "3/5"),
        ("u_3_4_y", 0.8, "4/5"),
        ("D_h_3_4", 9.6, "∇h(1,2)·⟨3/5,4/5⟩"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for campo_expr, campo_num in [("h_x", "h_x_1_2"), ("h_y", "h_y_1_2")]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (1, 2)):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (1,2).")
    if _como_bool(ns.get("v_3_4_unitaria")) is not False:
        fallas.append("Revisá v_3_4_unitaria: v=⟨3,4⟩ tiene norma 5, no 1; "
                      "no es una dirección unitaria.")
    if not _dominio_R2_ok(ns.get("dominio_h")):
        fallas.append("Revisá dominio_h: h es un polinomio en dos variables; "
                      "su dominio natural es ℝ².")
    if not fallas:
        _reportar(True, "Lo automático está bien: h_x, h_y, las derivadas "
                        "direccionales, la normalización de ⟨3,4⟩ y el dominio.",
                  "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _Ix3(x, y):
    return -2 * (x - 40)


def _Iy3(x, y):
    return -4 * (y - 30)


def verificar_ej3(ns):
    """Ejercicio 3: gradiente de I, máximo, mínimo y gradiente nulo."""
    nombres = ["I_x", "I_y", "I_x_46_34", "I_y_46_34", "norma_grad_I",
               "u_max_I_x", "u_max_I_y", "D_u_max_I", "u_min_I_x",
               "u_min_I_y", "D_u_min_I", "D_diag_I", "grad_cero_x",
               "grad_cero_y", "letra_interpretacion", "letra_grad_cero",
               "unidad_norma_grad_I", "explicacion_max"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    pts = [(40.0, 30.0), (46.0, 34.0), (50.0, 40.0)]
    for nombre, esperado in [("I_x", _Ix3), ("I_y", _Iy3)]:
        if not _expresion_bi_ok(ns.get(nombre), esperado, pts):
            fallas.append("Revisá " + nombre + ": usá la derivada de "
                          "100−(x−40)²−2(y−30)² respecto de la variable activa.")
    for nombre, esperado, pista in [
        ("I_x_46_34", -12.0, "I_x(46,34)"),
        ("I_y_46_34", -16.0, "I_y(46,34)"),
        ("norma_grad_I", 20.0, "√((−12)²+(−16)²)=20"),
        ("u_max_I_x", -0.6, "−12/20"),
        ("u_max_I_y", -0.8, "−16/20"),
        ("D_u_max_I", 20.0, "‖∇I(46,34)‖"),
        ("u_min_I_x", 0.6, "−u*_x"),
        ("u_min_I_y", 0.8, "−u*_y"),
        ("D_u_min_I", -20.0, "−‖∇I(46,34)‖"),
        ("D_diag_I", -28 / math.sqrt(2), "∇I·⟨1,1⟩/√2"),
        ("grad_cero_x", 40.0, "x donde I_x=0"),
        ("grad_cero_y", 30.0, "y donde I_y=0"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for campo_expr, campo_num in [("I_x", "I_x_46_34"),
                                  ("I_y", "I_y_46_34")]:
        if not _coincide_expresion_numero(ns.get(campo_expr),
                                          ns.get(campo_num), (46, 34)):
            fallas.append("La expresión " + campo_expr + " no coincide con "
                          + campo_num + " al evaluar en (46,34).")
    if not _letra_ok(ns.get("letra_interpretacion"), "B"):
        fallas.append("Revisá letra_interpretacion: la máxima tasa es "
                      "‖∇I‖ y la dirección es el gradiente unitario.")
    if not _letra_ok(ns.get("letra_grad_cero"), "C"):
        fallas.append("Revisá letra_grad_cero: en (40,30), ∇I=0 y todas "
                      "las derivadas direccionales valen 0; no hay dirección "
                      "de máximo crecimiento definida.")
    if not _unidad_puntos_millon_ok(ns.get("unidad_norma_grad_I")):
        fallas.append("Revisá unidad_norma_grad_I: puntos por millón de ARS "
                      "porque x e y están en millones de ARS.")
    if not fallas:
        _reportar(True, "Lo automático está bien: ∇I, su norma, u*, D_u*, "
                        "u_min, la tasa mínima, el gradiente nulo, la letra "
                        "y la unidad.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): nivel, C-S y unidades heterogéneas."""
    nombres = ["nivel_I_46_34", "producto_nivel", "D_diag_I",
               "desigualdad_cumple", "C_b_5_10", "C_d_5_10",
               "unidad_C_b", "unidad_C_d", "letra_unidades",
               "letra_nivel", "explicacion_unidades", "recomendacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("nivel_I_46_34", 32.0, "I(46,34)"),
        ("producto_nivel", 0.0, "∇I(46,34)·⟨4,−3⟩=0"),
        ("D_diag_I", -28 / math.sqrt(2), "∇I(46,34)·⟨1,1⟩/√2"),
        ("C_b_5_10", 480.0, "C_b(5,10)=8bd+80"),
        ("C_d_5_10", 206.5485, "C_d(5,10)=4b²+25+30e^(d/10)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("desigualdad_cumple")) is not True:
        fallas.append("Revisá desigualdad_cumple: |D_diag_I|≈19,7990≤20; "
                      "se cumple la cota de Cauchy–Schwarz.")
    for nombre, esperado in [("unidad_C_b", "ARS/bulto"),
                             ("unidad_C_d", "ARS/km")]:
        if not _unidad_ok2(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": C_b divide por bultos y "
                          "C_d por km.")
    if not _letra_ok(ns.get("letra_unidades"), "A"):
        fallas.append("Revisá letra_unidades: con bultos y km las componentes "
                      "tienen unidades distintas y la norma no es una tasa "
                      "única comparable.")
    if not _letra_ok(ns.get("letra_nivel"), "D"):
        fallas.append("Revisá letra_nivel: la ortogonalidad requiere "
                      "diferenciabilidad, curva suave y ∇I≠0.")
    if not fallas:
        _reportar(True, "Lo automático está bien: el nivel, la ortogonalidad, "
                        "la cota de Cauchy–Schwarz, las unidades de C y las "
                        "dos letras.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
