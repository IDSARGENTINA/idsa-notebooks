"""Ayudas del notebook U2.1 · Reglas de derivación y regla de la cadena (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las expresiones se evalúan en algunos puntos con un AST restringido: se aceptan
potencias, productos, cocientes, e^u/exp(u), ln(u)/log(u) y raíces. Las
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


OPCIONES_EJ4 = {
    "A": "Omitir B′(d)=3 deja E′(B(d)); en d=1 vale 108 ARS/bulto y hay que "
         "multiplicar por 3 bultos/km para obtener la tasa correcta.",
    "B": "Omitir B′(d)=3 deja E′(B(d)); como E′ ya es la derivada de E, "
         "el resultado 108 ARS/bulto ya es la tasa correcta en d=1.",
    "C": "Omitir B′(d) deja T′(d)=3 ARS/km; el factor de la cadena se suma "
         "después, no se multiplica.",
    "D": "Omitir E′(B(d)) deja B′(d)=3; en d=1 la tasa es 3 ARS/km y el "
         "error se corrige sumando la derivada exterior.",
}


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


def _expresion_ok(valor, variable, esperado, puntos, tol=1e-7):
    t = _normaliza_expresion(valor)
    try:
        arbol = ast.parse(t, mode="eval")
    except SyntaxError:
        return False
    for p in puntos:
        env = {variable: float(p), "e": math.e,
               "ln": math.log, "log": math.log, "exp": math.exp,
               "sqrt": math.sqrt, "emodel": _E, "eprima": _Ep,
               "bmodel": lambda x: 3 * x + 2,
               "bprima": lambda x: 3.0}
        try:
            a = _eval_ast(arbol, env)
            b = float(esperado(p))
        except (ValueError, TypeError, ZeroDivisionError, OverflowError,
                KeyError):
            return False
        try:
            if not (math.isfinite(a) and math.isclose(a, b, rel_tol=tol,
                                                       abs_tol=tol)):
                return False
        except TypeError:
            return False
    return True


def _conjunto_R_ok(valor):
    t = _texto(valor).replace(" ", "").replace("−", "-")
    t = t.replace("ℝ", "r").replace("+∞", "∞")
    return t in {"r", "reales", "todoslosreales", "(-∞,∞)"}


def _dominio_R_menos_dos_ok(valor):
    crudo = str(valor).replace("≠", "!=").replace("−", "-")
    t = _texto(crudo).replace(" ", "")
    t = t.replace("ℝ", "r").replace("∖", "\\")
    aceptados = {
        "r\\{-2}", "r-{-2}", "r\\{ -2 }".replace(" ", ""),
        "(-∞,-2)∪(-2,∞)", "(-∞,-2)u(-2,∞)",
        "x!=-2", "x≠-2", "b!=-2", "b≠-2",
    }
    return t in aceptados


def _dominio_positivo_ok(valor):
    t = _texto(valor).replace(" ", "").replace("−", "-")
    return t in {"(0,∞)", "x>0", "b>0", "0<x", "0<b"}


def _dominio_r_ok(valor):
    crudo = str(valor).replace("−", "-")
    t = _texto(crudo).replace(" ", "").replace("*", "")
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    return t in {"x>-1/2", "x>-.5", "x>-0.5", "(-1/2,∞)", "(-0.5,∞)",
                 "2x+1>0"}


def _unidad_ok(valor, esperado):
    """Normaliza unidades simples: ARS/bulto², ARS por bulto, ARS/km."""
    t = _texto(valor).replace(" ", "").replace("por", "/")
    t = t.replace("**2", "2").replace("^2", "2").replace("²", "2")
    return t == esperado


def _E(b):
    return 2 * b**3 - 5 * b**2 + 8 * b + 20


def _Ep(b):
    return 6 * b * b - 10 * b + 8


def _R(b):
    return (b * b + 4) / (b + 2)


def _Rp(b):
    return (b * b + 4 * b - 4) / (b + 2) ** 2


def _T(d):
    return _E(3 * d + 2)


def _Tp(d):
    return _Ep(3 * d + 2) * 3


def verificar_ej1(ns):
    """Ejercicio 1: E, R, sus derivadas, evaluación y control numérico."""
    nombres = ["E_prima", "R_prima", "E_prima_2", "R_prima_2",
               "cociente_E_2", "cociente_R_2", "dominio_E_prima",
               "dominio_R_prima", "unidad_E_prima", "unidad_R_prima"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _expresion_ok(ns.get("E_prima"), "b", _Ep, [0, 1, 2, 3, 5]):
        fallas.append("Revisá E_prima: aplicá potencia, múltiplo y suma "
                      "término a término; escribí una expresión en b.")
    if not _expresion_ok(ns.get("R_prima"), "b", _Rp, [0, 1, 2, 3, 5]):
        fallas.append("Revisá R_prima: usá cociente con v=b+2; recordá v² y "
                      "el signo de u′v−uv′.")
    if not _numero_igual(ns.get("E_prima_2"), 12.0):
        fallas.append("Revisá E_prima_2: sustituí b=2 en E′.")
    if not _numero_igual(ns.get("R_prima_2"), 0.5):
        fallas.append("Revisá R_prima_2: sustituí b=2 en R′.")
    if not _numero_cerca(ns.get("cociente_E_2"), 12.007002, 1e-4):
        fallas.append("Revisá cociente_E_2: (E(2+h)−E(2))/h con h=0,001; "
                      "redondeá a seis decimales.")
    if not _numero_cerca(ns.get("cociente_R_2"), 0.500125, 1e-4):
        fallas.append("Revisá cociente_R_2: (R(2+h)−R(2))/h con h=0,001; "
                      "redondeá a seis decimales.")
    if not _conjunto_R_ok(ns.get("dominio_E_prima")):
        fallas.append("Revisá dominio_E_prima: E′ es una polinómica; "
                      "escribí R.")
    if not _dominio_R_menos_dos_ok(ns.get("dominio_R_prima")):
        fallas.append("Revisá dominio_R_prima: R′ exige b+2≠0; escribí "
                      "R\\{−2} (o un intervalo equivalente).")
    if not _unidad_ok(ns.get("unidad_E_prima"), "ars/bulto"):
        fallas.append("Revisá unidad_E_prima: E′ se mide en ARS/bulto.")
    if not _unidad_ok(ns.get("unidad_R_prima"), "ars/bulto2"):
        fallas.append("Revisá unidad_R_prima: R′ se mide en ARS/bulto².")
    if not fallas:
        _reportar(True, "Lo automático está bien: E′, R′, los valores, "
                        "los cocientes, los dominios y las unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _f_ej2(x):
    return (x * x + 1) * (x**3 - 2)


def _fp_ej2(x):
    return 5 * x**4 + 3 * x * x - 4 * x


def _g_ej2(x):
    return (3 * x * x + 1) / (x - 2)


def _gp_ej2(x):
    return (3 * x * x - 12 * x - 1) / (x - 2) ** 2


def _h_ej2(x):
    return 4 * math.exp(x) - 3 * math.log(x)


def _hp_ej2(x):
    return 4 * math.exp(x) - 3 / x


def verificar_ej2(ns):
    """Ejercicio 2: producto, cociente, e^x y ln x."""
    nombres = ["f_prima", "g_prima", "h_prima", "f_prima_1", "g_prima_1",
               "h_prima_1", "dominio_h_prima"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _expresion_ok(ns.get("f_prima"), "x", _fp_ej2, [0, 1, 2, 3]):
        fallas.append("Revisá f_prima: es un producto; usá u′v+uv′.")
    if not _expresion_ok(ns.get("g_prima"), "x", _gp_ej2, [0, 1, 3, 4]):
        fallas.append("Revisá g_prima: es un cociente; recordá el numerador "
                      "u′v−uv′ y el denominador v².")
    if not _expresion_ok(ns.get("h_prima"), "x", _hp_ej2, [0.5, 1, 2, 3]):
        fallas.append("Revisá h_prima: usá d/dx(e^x)=e^x y d/dx(ln x)=1/x.")
    if not _numero_igual(ns.get("f_prima_1"), 4.0):
        fallas.append("Revisá f_prima_1: evaluá f′ en x=1.")
    if not _numero_igual(ns.get("g_prima_1"), -10.0):
        fallas.append("Revisá g_prima_1: evaluá g′ en x=1.")
    if not _numero_cerca(ns.get("h_prima_1"), 4 * math.e - 3, 0.001):
        fallas.append("Revisá h_prima_1: h′(1)=4e−3≈7,873.")
    if not _dominio_positivo_ok(ns.get("dominio_h_prima")):
        fallas.append("Revisá dominio_h_prima: ln x exige x>0.")
    if not fallas:
        _reportar(True, "Lo automático está bien: f′, g′, h′, los valores "
                        "en x=1 y el dominio de h′.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def _int1(x):
    return 3 * x - 4


def _ext1(u):
    return u**5


def _der1(x):
    return 15 * (3 * x - 4) ** 4


def _int2(x):
    return x * x + 2 * x


def _ext2(u):
    return math.exp(u)


def _der2(x):
    return (2 * x + 2) * math.exp(x * x + 2 * x)


def _int3(x):
    return 2 * x + 1


def _ext3(u):
    return math.log(u)


def _der3(x):
    return 2 / (2 * x + 1)


def verificar_ej3(ns):
    """Ejercicio 3: capas, factor g′ y derivada de tres compuestas."""
    nombres = []
    for i in range(1, 4):
        nombres += ["interior_" + str(i), "exterior_" + str(i),
                    "factor_" + str(i), "derivada_" + str(i)]
    nombres.append("dominio_r")
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for i, intf, extf, xf, uf, pistas in [
        (1, _int1, _ext1, [0, 1, 2], [1, 2, 3],
         "p: exterior u⁵, interior 3x−4; factor 3"),
        (2, _int2, _ext2, [0, 1, 2], [1, 2, 3],
         "q: exterior e^u, interior x²+2x; factor 2x+2"),
        (3, _int3, _ext3, [0, 1, 2], [1, 2, 3],
         "r: exterior ln(u), interior 2x+1; factor 2"),
    ]:
        if not _expresion_ok(ns.get("interior_" + str(i)), "x", intf, xf):
            fallas.append("Revisá interior_" + str(i) + ": " + pistas[:80] + ".")
        if not _expresion_ok(ns.get("exterior_" + str(i)), "u", extf, uf):
            fallas.append("Revisá exterior_" + str(i) + ": escribí la capa "
                          "exterior como función de u.")
    # El factor es la derivada de la capa interior.
    for i, factorf, xf, pistas in [
        (1, lambda x: 3.0, [0, 1, 2], "interior 3x−4"),
        (2, lambda x: 2 * x + 2, [0, 1, 2], "interior x²+2x"),
        (3, lambda x: 2.0, [0, 1, 2], "interior 2x+1"),
    ]:
        if not _expresion_ok(ns.get("factor_" + str(i)), "x", factorf, xf):
            fallas.append("Revisá factor_" + str(i) + ": derivá la capa "
                          "interior (" + pistas + ").")
    for i, derf, xf, pistas in [
        (1, _der1, [0, 1, 2], "p(x)=(3x−4)^5"),
        (2, _der2, [0, 1, 2], "q(x)=e^{x²+2x}"),
        (3, _der3, [0, 1, 2], "r(x)=ln(2x+1)"),
    ]:
        if not _expresion_ok(ns.get("derivada_" + str(i)), "x", derf, xf):
            fallas.append("Revisá derivada_" + str(i) + ": usá exterior′"
                          "(interior)·interior′ en " + pistas + ".")
    if not _dominio_r_ok(ns.get("dominio_r")):
        fallas.append("Revisá dominio_r: ln(2x+1) exige 2x+1>0; escribí "
                      "x>−1/2 o (-1/2,∞).")
    if not fallas:
        _reportar(True, "Lo automático está bien: las capas, los factores "
                        "g′, las tres derivadas y el dominio de r.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): T(d)=E(B(d)), cadena, unidades y control."""
    nombres = ["B_prima", "T_prima", "T_prima_1", "T_prima_2",
               "unidad_T_prima", "cociente_T_1", "cambio_real_01",
               "aprox_lineal_01", "diferencia_1km", "sin_B_prima_1",
               "letra_error_cadena", "explicacion_integrador"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _numero_igual(ns.get("B_prima"), 3.0):
        fallas.append("Revisá B_prima: B(d)=3d+2.")
    if not _expresion_ok(ns.get("T_prima"), "d", _Tp,
                         [0, 0.5, 1, 2, 4]):
        fallas.append("Revisá T_prima: T′(d)=E′(B(d))·B′(d).")
    if not _numero_igual(ns.get("T_prima_1"), 324.0):
        fallas.append("Revisá T_prima_1: evaluá T′ en d=1.")
    if not _numero_igual(ns.get("T_prima_2"), 936.0):
        fallas.append("Revisá T_prima_2: evaluá T′ en d=2.")
    if not _unidad_ok(ns.get("unidad_T_prima"), "ars/km"):
        fallas.append("Revisá unidad_T_prima: T′ mide ARS por km.")
    if not _numero_cerca(ns.get("cociente_T_1"), 324.225054, 1e-4):
        fallas.append("Revisá cociente_T_1: (T(1+h)−T(1))/h con h=0,001.")
    if not _numero_cerca(ns.get("cambio_real_01"), 3.262554, 1e-4):
        fallas.append("Revisá cambio_real_01: T(1,01)−T(1).")
    if not _numero_cerca(ns.get("aprox_lineal_01"), 3.24, 1e-6):
        fallas.append("Revisá aprox_lineal_01: T′(1)·0,01.")
    if not _numero_igual(ns.get("diferencia_1km"), 603.0):
        fallas.append("Revisá diferencia_1km: T(2)−T(1), un salto de 1 km.")
    if not _numero_igual(ns.get("sin_B_prima_1"), 108.0):
        fallas.append("Revisá sin_B_prima_1: E′(B(1)) sin multiplicar por B′.")
    if not _letra_ok(ns.get("letra_error_cadena"), "A"):
        fallas.append("Revisá letra_error_cadena: omitir B′ deja E′(B(d)); "
                      "en d=1 vale 108 y falta multiplicar por 3.")
    if not fallas:
        _reportar(True, "Lo automático está bien: B′, T′, los dos valores, "
                        "la unidad, los controles y la letra del error.",
                  "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
