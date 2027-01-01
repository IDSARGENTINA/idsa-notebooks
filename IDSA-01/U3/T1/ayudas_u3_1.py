"""Ayudas del notebook U3.1 · Vectores, norma y producto escalar (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Para constantes se aceptan números o expresiones como sqrt(3950). Las
explicaciones escritas no se evalúan automáticamente.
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




def _indefinida_ok(valor):
    """Acepta respuestas que declaren que la proyección no está definida."""
    t = _texto(valor)
    if "indefin" in t or "undefin" in t:
        return True
    for frase in ("no se define", "no esta definida", "no definida",
                  "no existe", "no aplica", "no hay direccion"):
        if frase in t:
            return True
    return False


def _adimensional_ok(valor):
    t = _texto(valor).replace(" ", "")
    if "adimensional" in t:
        return "noesadimensional" not in t
    return t in {"sinunidades", "sinunidad", "notieneunidades",
                 "notieneunidad", "1"}


def _unidad_montos_ok(valor):
    t = _texto(valor).replace(" ", "").replace("²", "2")
    return "ars" in t and "mil" in t and "2" not in t and "/" not in t


def _unidad_dot_ok(valor):
    t = _texto(valor).replace(" ", "").replace("²", "2")
    return "ars" in t and "mil" in t and ("2" in t or "cuadrado" in t)


def verificar_ej1(ns):
    """Ejercicio 1: suma, múltiplo, norma, unitario y escala."""
    nombres = ["ej1_suma_x", "ej1_suma_y", "ej1_suma_z",
               "ej1_escalar_x", "ej1_escalar_y", "ej1_escalar_z",
               "ej1_norma_a", "ej1_norma_b", "ej1_norma_suma",
               "ej1_norma_escalar", "ej1_unit_a_x", "ej1_unit_a_y",
               "ej1_unit_a_z", "ej1_escala_cumple"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej1_suma_x", 4.0, "componente x de a+b"),
        ("ej1_suma_y", -2.0, "componente y de a+b"),
        ("ej1_suma_z", 6.0, "componente z de a+b"),
        ("ej1_escalar_x", 2.0, "componente x de 2a"),
        ("ej1_escalar_y", -4.0, "componente y de 2a"),
        ("ej1_escalar_z", 4.0, "componente z de 2a"),
        ("ej1_norma_a", 3.0, "‖a‖"),
        ("ej1_norma_b", 5.0, "‖b‖"),
        ("ej1_norma_suma", math.sqrt(56.0), "‖a+b‖"),
        ("ej1_norma_escalar", 6.0, "‖2a‖"),
        ("ej1_unit_a_x", 1 / 3, "componente x de a/‖a‖"),
        ("ej1_unit_a_y", -2 / 3, "componente y de a/‖a‖"),
        ("ej1_unit_a_z", 2 / 3, "componente z de a/‖a‖"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej1_escala_cumple")) is not True:
        fallas.append("Revisá ej1_escala_cumple: ‖2a‖=2‖a‖; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: suma, múltiplo, normas, "
                        "unitario y la relación de escala.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: producto escalar, ángulo, C-S y ortogonalidad."""
    nombres = ["ej2_dot", "ej2_norma_u", "ej2_norma_v", "ej2_cos",
               "ej2_theta_rad", "ej2_theta_deg", "ej2_dot_w",
               "ej2_theta_w_deg", "ej2_cumple_cs", "ej2_cs_izq",
               "ej2_cs_der", "ej2_ortogonal_w"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    nu = math.sqrt(21.0)
    nv = math.sqrt(35.0)
    cos_uv = 5.0 / (nu * nv)
    theta_uv = math.acos(cos_uv)
    for nombre, valor, pista in [
        ("ej2_dot", 5.0, "u·v"),
        ("ej2_norma_u", nu, "‖u‖"),
        ("ej2_norma_v", nv, "‖v‖"),
        ("ej2_cos", cos_uv, "cosθ de u y v"),
        ("ej2_theta_rad", theta_uv, "θ de u y v en radianes"),
        ("ej2_theta_deg", math.degrees(theta_uv), "θ de u y v en grados"),
        ("ej2_dot_w", 0.0, "u·w"),
        ("ej2_theta_w_deg", 90.0, "θ de u y w en grados"),
        ("ej2_cs_izq", 5.0, "|u·v|"),
        ("ej2_cs_der", nu * nv, "‖u‖‖v‖"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, pista in [("ej2_cumple_cs", "C-S se cumple con estos datos"),
                          ("ej2_ortogonal_w", "u·w=0 y ambos son no nulos")]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: dot, normas, ángulo, C-S "
                        "y ortogonalidad.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: proyecciones sobre t y r, signo, unidades y cero."""
    nombres = ["ej3_dot_st", "ej3_norma_t", "ej3_escalar_t",
               "ej3_vector_t_x", "ej3_vector_t_y", "ej3_vector_t_z",
               "ej3_dot_sr", "ej3_norma_r", "ej3_escalar_r",
               "ej3_vector_r_x", "ej3_vector_r_y", "ej3_vector_r_z",
               "ej3_unidad_escalar", "ej3_sobre_cero"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej3_dot_st", 12.0, "s·t"),
        ("ej3_norma_t", 3.0, "‖t‖"),
        ("ej3_escalar_t", 4.0, "proyección escalar de s sobre t"),
        ("ej3_vector_t_x", 8 / 3, "componente x de la proyección sobre t"),
        ("ej3_vector_t_y", 8 / 3, "componente y de la proyección sobre t"),
        ("ej3_vector_t_z", 4 / 3, "componente z de la proyección sobre t"),
        ("ej3_dot_sr", -3.0, "s·r"),
        ("ej3_norma_r", math.sqrt(2.0), "‖r‖"),
        ("ej3_escalar_r", -3 / math.sqrt(2.0),
         "proyección escalar de s sobre r"),
        ("ej3_vector_r_x", 0.0, "componente x de la proyección sobre r"),
        ("ej3_vector_r_y", 1.5, "componente y de la proyección sobre r"),
        ("ej3_vector_r_z", 1.5, "componente z de la proyección sobre r"),
    ]:
        if not _constante_ok(ns.get(nombre), valor):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _unidad_montos_ok(ns.get("ej3_unidad_escalar")):
        fallas.append("Revisá ej3_unidad_escalar: la proyección escalar "
                      "tiene la unidad de s (miles de ARS).")
    if not _indefinida_ok(ns.get("ej3_sobre_cero")):
        fallas.append("Revisá ej3_sobre_cero: si el vector sobre el que se "
                      "proyecta es cero, no hay dirección y la proyección "
                      "no está definida.")
    if not fallas:
        _reportar(True, "Lo automático está bien: proyecciones, signo, "
                        "unidad y el caso de vector cero.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): perfiles, normas, coseno y límites."""
    nombres = ["ej4_norma_u", "ej4_norma_v", "ej4_dot", "ej4_cos",
               "ej4_theta_rad", "ej4_theta_deg",
               "ej4_u_unit_1", "ej4_u_unit_2", "ej4_u_unit_3",
               "ej4_u_unit_4", "ej4_v_unit_1", "ej4_v_unit_2",
               "ej4_v_unit_3", "ej4_v_unit_4", "ej4_proj_escalar",
               "ej4_proj_vector_1", "ej4_proj_vector_2",
               "ej4_proj_vector_3", "ej4_proj_vector_4", "ej4_cs_der",
               "ej4_cumple_cs", "ej4_cos_2u", "ej4_unidad_dot",
               "ej4_unidad_cos", "ej4_letra_coseno",
               "ej4_letra_unidades", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, valor, pista in [
        ("ej4_norma_u", 62.8490254499, "‖u‖ con las cuatro categorías"),
        ("ej4_norma_v", 64.3583716388, "‖v‖ con las cuatro categorías"),
        ("ej4_dot", 4010.0, "u·v"),
        ("ej4_cos", 0.9913814251, "cosθ de u y v"),
        ("ej4_theta_rad", 0.1313848045, "θ de u y v en radianes"),
        ("ej4_theta_deg", 7.527795, "θ de u y v en grados"),
        ("ej4_u_unit_1", 0.47733437, "componente 1 de u/‖u‖"),
        ("ej4_u_unit_2", 0.71600156, "componente 2 de u/‖u‖"),
        ("ej4_u_unit_3", 0.31822291, "componente 3 de u/‖u‖"),
        ("ej4_u_unit_4", 0.39777864, "componente 4 de u/‖u‖"),
        ("ej4_v_unit_1", 0.37291186, "componente 1 de v/‖v‖"),
        ("ej4_v_unit_2", 0.76136171, "componente 2 de v/‖v‖"),
        ("ej4_v_unit_3", 0.27968389, "componente 3 de v/‖v‖"),
        ("ej4_v_unit_4", 0.45060183, "componente 4 de v/‖v‖"),
        ("ej4_proj_escalar", 62.30735642,
         "proyección escalar de u sobre v"),
        ("ej4_proj_vector_1", 23.2351521, "componente 1 de la proyección"),
        ("ej4_proj_vector_2", 47.43843554, "componente 2 de la proyección"),
        ("ej4_proj_vector_3", 17.42636408, "componente 3 de la proyección"),
        ("ej4_proj_vector_4", 28.07580879, "componente 4 de la proyección"),
        ("ej4_cs_der", 4044.860937041063, "‖u‖‖v‖"),
        ("ej4_cos_2u", 0.9913814251, "coseno con 2u y v"),
    ]:
        tol = 0.02 if nombre == "ej4_cs_der" else 1e-3
        if not _constante_ok(ns.get(nombre), valor, tol=tol):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej4_cumple_cs")) is not True:
        fallas.append("Revisá ej4_cumple_cs: |u·v|=4010 ≤ ‖u‖‖v‖; "
                      "es verdadero.")
    if not _unidad_dot_ok(ns.get("ej4_unidad_dot")):
        fallas.append("Revisá ej4_unidad_dot: u·v suma productos de miles "
                      "de ARS, así que queda en (miles de ARS)².")
    if not _adimensional_ok(ns.get("ej4_unidad_cos")):
        fallas.append("Revisá ej4_unidad_cos: el coseno es adimensional.")
    if not _letra_ok(ns.get("ej4_letra_coseno"), "B"):
        fallas.append("Revisá ej4_letra_coseno: con u y v no nulos, el "
                      "coseno está en [−1,1], mide alineación y no cambia "
                      "con λ>0.")
    if not _letra_ok(ns.get("ej4_letra_unidades"), "A"):
        fallas.append("Revisá ej4_letra_unidades: con unidades distintas, "
                      "la norma suma términos heterogéneos; hay que "
                      "estandarizar o declarar una métrica.")
    if not fallas:
        _reportar(True, "Lo automático está bien: normas, dot, coseno, "
                        "ángulo, unitarios, proyección, C-S, escala y "
                        "unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
