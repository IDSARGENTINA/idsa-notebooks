"""Ayudas del notebook U3.2 · Matrices: operaciones y propiedades (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las matrices se responden como listas de listas (o arrays de NumPy). Las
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
    t = _texto(valor).replace(" ", "").replace("²", "2")
    return "ars" in t and "mil" in t and "2" not in t and "/" not in t


def _unidad_dot_ok(valor):
    t = _texto(valor).replace(" ", "").replace("²", "2")
    con_potencia = "ars" in t and "mil" in t and ("2" in t or "cuadrado" in t)
    con_producto = (t.count("milesdears") == 2
                    and any(s in t for s in ("×", "x", "*")))
    return con_potencia or con_producto


def verificar_ej1(ns):
    """Ejercicio 1: dimensiones, suma, escalar y transpuesta."""
    nombres = ["ej1_dim_E", "ej1_dim_F", "ej1_dim_suma", "ej1_dim_escalar",
               "ej1_dim_transpuesta_E", "ej1_suma", "ej1_escalar",
               "ej1_transpuesta_E", "ej1_transpuesta_F"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, f, c, pista in [
        ("ej1_dim_E", 2, 3, "E tiene dos filas y tres columnas"),
        ("ej1_dim_F", 2, 3, "F tiene dos filas y tres columnas"),
        ("ej1_dim_suma", 2, 3, "la suma conserva la dimensión 2×3"),
        ("ej1_dim_escalar", 2, 3, "el escalar conserva la dimensión 2×3"),
        ("ej1_dim_transpuesta_E", 3, 2, "Eᵀ invierte filas y columnas"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("ej1_suma", [[1, 5, 6], [5, 1, 6]], "suma de E y F"),
        ("ej1_escalar", [[3, 9, 15], [6, 0, 12]], "3E"),
        ("ej1_transpuesta_E", [[1, 2], [3, 0], [5, 4]], "Eᵀ"),
        ("ej1_transpuesta_F", [[0, 3], [2, 1], [1, 2]], "Fᵀ"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: dimensiones, suma, "
                        "escalar y transpuestas.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: Ax, productos, identidad y transpuesta."""
    nombres = ["ej2_dim_M", "ej2_dim_s", "ej2_dim_Ms", "ej2_Ms",
               "ej2_MN", "ej2_NM", "ej2_dim_MN", "ej2_dim_NM",
               "ej2_no_conmutan", "ej2_MNT", "ej2_NTMT",
               "ej2_transpuesta_ok", "ej2_identidad_ok",
               "ej2_columnas_ok"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, f, c, pista in [
        ("ej2_dim_M", 2, 2, "M es 2×2"),
        ("ej2_dim_s", 2, 1, "s es un vector columna 2×1"),
        ("ej2_dim_Ms", 2, 1, "M s es 2×1"),
        ("ej2_dim_MN", 2, 2, "M N es 2×2"),
        ("ej2_dim_NM", 2, 2, "N M es 2×2"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("ej2_Ms", [[8], [3]], "M s"),
        ("ej2_MN", [[4, 3], [-2, 2]], "M N"),
        ("ej2_NM", [[3, -1], [5, 3]], "N M"),
        ("ej2_MNT", [[4, -2], [3, 2]], "(MN)ᵀ"),
        ("ej2_NTMT", [[4, -2], [3, 2]], "NᵀMᵀ"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, pista in [
        ("ej2_no_conmutan", "MN y NM son distintas con ambos productos 2×2"),
        ("ej2_transpuesta_ok", "(MN)ᵀ=NᵀMᵀ"),
        ("ej2_identidad_ok", "I₂M=M=MI₂"),
        ("ej2_columnas_ok", "Ms = s₁ col₁(M)+s₂ col₂(M)"),
    ]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: Ax por filas y columnas, "
                        "MN, NM, identidad y transpuesta.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: Xw, XᵀX, Xᵀy y XXᵀ sin resolver U3.3."""
    nombres = ["ej3_dim_X", "ej3_dim_w", "ej3_dim_y", "ej3_Xw",
               "ej3_dim_Xw", "ej3_XTX", "ej3_dim_XTX",
               "ej3_XTX_simetrica", "ej3_XTy", "ej3_dim_XTy",
               "ej3_XXT", "ej3_dim_XXT", "ej3_XXT_simetrica",
               "ej3_unidad_Xw", "ej3_unidad_XTX"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, f, c, pista in [
        ("ej3_dim_X", 3, 2, "X es 3×2 (tres sucursales, dos categorías)"),
        ("ej3_dim_w", 2, 1, "w es 2×1"),
        ("ej3_dim_y", 3, 1, "y es 3×1"),
        ("ej3_dim_Xw", 3, 1, "Xw es 3×1"),
        ("ej3_dim_XTX", 2, 2, "XᵀX es 2×2"),
        ("ej3_dim_XTy", 2, 1, "Xᵀy es 2×1"),
        ("ej3_dim_XXT", 3, 3, "XXᵀ es 3×3"),
    ]:
        if not _dim_ok(ns.get(nombre), f, c):
            fallas.append("Revisá " + nombre + ": " + pista + ".")
    for nombre, esperado, pista in [
        ("ej3_Xw", [[10], [5], [8]], "Xw"),
        ("ej3_XTX", [[21, 19], [19, 29]], "XᵀX"),
        ("ej3_XTy", [[84], [104]], "Xᵀy"),
        ("ej3_XXT", [[20, 10, 16], [10, 10, 14], [16, 14, 20]], "XXᵀ"),
    ]:
        if not _matriz_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, pista in [
        ("ej3_XTX_simetrica", "XᵀX coincide con su transpuesta"),
        ("ej3_XXT_simetrica", "XXᵀ coincide con su transpuesta"),
    ]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es verdadero.")
    if not _unidad_montos_ok(ns.get("ej3_unidad_Xw")):
        fallas.append("Revisá ej3_unidad_Xw: X está en miles de ARS, w es "
                      "adimensional y Xw queda en miles de ARS.")
    if not _unidad_dot_ok(ns.get("ej3_unidad_XTX")):
        fallas.append("Revisá ej3_unidad_XTX: el producto de dos montos "
                      "queda en (miles de ARS)².")
    if not fallas:
        _reportar(True, "Lo automático está bien: Xw, XᵀX, Xᵀy, XXᵀ, "
                        "dimensiones, simetría y unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: no cancelación, interpretación y explicación."""
    nombres = ["ej4_KD", "ej4_KO", "ej4_dim_KD", "ej4_D_distinta_O",
               "ej4_no_cancela", "ej4_letra_columnas",
               "ej4_letra_cancelacion", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, pista in [("ej4_KD", "K D"), ("ej4_KO", "K O")]:
        if not _matriz_ok(ns.get(nombre), [[0, 0], [0, 0]]):
            fallas.append("Revisá " + nombre + ": es la matriz cero 2×2.")
    if not _dim_ok(ns.get("ej4_dim_KD"), 2, 2):
        fallas.append("Revisá ej4_dim_KD: K y D son 2×2, así que KD es 2×2.")
    if _como_bool(ns.get("ej4_D_distinta_O")) is not True:
        fallas.append("Revisá ej4_D_distinta_O: D=[[2,0],[-1,0]] no es la "
                      "matriz cero.")
    if _como_bool(ns.get("ej4_no_cancela")) is not True:
        fallas.append("Revisá ej4_no_cancela: de KD=KO no se puede cancelar "
                      "K; D y O son distintas.")
    if not _letra_ok(ns.get("ej4_letra_columnas"), "B"):
        fallas.append("Revisá ej4_letra_columnas: Ms combina las columnas "
                      "de M con coeficientes s; da (8,3)ᵀ, de tamaño 2×1.")
    if not _letra_ok(ns.get("ej4_letra_cancelacion"), "B"):
        fallas.append("Revisá ej4_letra_cancelacion: KD=KO no permite "
                      "cancelar K; KD=0 no exige K=0 ni D=0.")
    if not fallas:
        _reportar(True, "Lo automático está bien: no cancelación, "
                        "interpretación de columnas y explicación.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
