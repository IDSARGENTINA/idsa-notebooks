"""Ayudas del notebook U4.1 · Datos, índices y sumatorias (IDSA-01).

La lógica de las verificaciones vive acá para que las celdas del notebook
queden cortas. Cada verificación imprime un mensaje que orienta y, en la
construcción del notebook (IDSA_VALIDAR=1), falla si la respuesta no es
correcta. El marcador ___ queda definido acá para que una celda de ejercicio
sin completar no corte con un NameError.

Las respuestas numéricas y booleanas se comparan con tolerancia; las listas
de hasta una dimensión se comparan elemento a elemento. Las explicaciones
escritas no se evalúan automáticamente.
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


def verificar_ej1(ns):
    """Ejercicio 1: sumatorias y notación con v=(1,3,5,9)."""
    nombres = ["ej1_v3", "ej1_n", "ej1_suma_v", "ej1_suma_const",
               "ej1_suma_2v", "ej1_suma_vmas1", "ej1_media_v",
               "ej1_suma_desv", "ej1_suma_desv2"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_v3", 5.0, "v₃ (tercer valor del vector)"),
        ("ej1_n", 4.0, "n=4"),
        ("ej1_suma_v", 18.0, "Σvᵢ=1+3+5+9"),
        ("ej1_suma_const", 8.0, "Σ c con c=2 y n=4: n·c=8"),
        ("ej1_suma_2v", 36.0, "Σ2vᵢ=2·Σvᵢ"),
        ("ej1_suma_vmas1", 22.0, "Σ(vᵢ+1)=Σvᵢ+n"),
        ("ej1_media_v", 4.5, "x̄=(1/n)Σvᵢ=18/4"),
        ("ej1_suma_desv", 0.0, "Σ(vᵢ−x̄)"),
        ("ej1_suma_desv2", 35.0, "Σ(vᵢ−x̄)²"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: índice, n, propiedades de "
                        "Σ, media y desviaciones.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: suma ponderada y doble suma con w y Y."""
    nombres = ["ej2_sum_w", "ej2_weighted_sum", "ej2_weighted_mean",
               "ej2_es_producto", "ej2_Y21", "ej2_shape_Y",
               "ej2_double_sum", "ej2_row_sums", "ej2_col_sums"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_sum_w", 10.0, "Σwᵢ=1+2+3+4"),
        ("ej2_weighted_sum", 58.0, "Σwᵢvᵢ"),
        ("ej2_weighted_mean", 5.8, "Σwᵢvᵢ / Σwᵢ"),
        ("ej2_Y21", 3.0, "y₂₁: fila 2, columna 1"),
        ("ej2_double_sum", 21.0, "ΣᵢΣⱼ yᵢⱼ=1+4+2+3+6+5"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _dim_ok(ns.get("ej2_shape_Y"), 2, 3):
        fallas.append("Revisá ej2_shape_Y: Y tiene 2 filas y 3 columnas.")
    if _como_bool(ns.get("ej2_es_producto")) is not False:
        fallas.append("Revisá ej2_es_producto: la doble suma no es un "
                      "producto matricial; es falso.")
    if not _vector_ok(ns.get("ej2_row_sums"), [7.0, 14.0]):
        fallas.append("Revisá ej2_row_sums: suma de cada fila, [7,14].")
    if not _vector_ok(ns.get("ej2_col_sums"), [4.0, 10.0, 7.0]):
        fallas.append("Revisá ej2_col_sums: suma de cada columna, [4,10,7].")
    if not fallas:
        _reportar(True, "Lo automático está bien: suma ponderada, media "
                        "ponderada y doble suma.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: variables, NA, muestra, frecuencias y acumuladas."""
    nombres = ["ej3_tipo_sucursal", "ej3_tipo_unidades", "ej3_tipo_precio",
               "ej3_tipo_canal", "ej3_tipo_nivel", "ej3_n", "ej3_p",
               "ej3_n_complete", "ej3_faltantes", "ej3_es_muestra",
               "ej3_na_es_cero", "ej3_canal_acumulable",
               "ej3_freq_mostrador", "ej3_freq_online",
               "ej3_rel_mostrador", "ej3_rel_online", "ej3_freq_bajo",
               "ej3_freq_medio", "ej3_freq_alto", "ej3_rel_bajo",
               "ej3_rel_medio", "ej3_rel_alto", "ej3_acum_bajo",
               "ej3_acum_medio", "ej3_acum_alto", "ej3_suma_horas",
               "ej3_media_horas", "ej3_suma_notas"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, tipo in [
        ("ej3_tipo_sucursal", "identificador"),
        ("ej3_tipo_unidades", "cuantitativa discreta"),
        ("ej3_tipo_precio", "cuantitativa continua"),
        ("ej3_tipo_canal", "categorica nominal"),
        ("ej3_tipo_nivel", "categorica ordinal"),
    ]:
        if not _tipo_ok(ns.get(nombre), tipo):
            fallas.append("Revisá " + nombre + ": tipo de variable.")
    for nombre, esperado, pista in [
        ("ej3_n", 6.0, "n=6 filas/sucursales"),
        ("ej3_p", 3.0, "p=3 variables de análisis (columnas del dataset sin identificador; incluye unidades, precio y canal, aunque canal no sea magnitud)"),
        ("ej3_n_complete", 5.0, "n_complete=5 unidades no faltantes"),
        ("ej3_faltantes", 1.0, "una fila con unidades NA"),
        ("ej3_freq_mostrador", 3.0, "mostrador: 3 filas"),
        ("ej3_freq_online", 3.0, "online: 3 filas"),
        ("ej3_rel_mostrador", 0.5, "3/6"),
        ("ej3_rel_online", 0.5, "3/6"),
        ("ej3_freq_bajo", 1.0, "bajo: 1"),
        ("ej3_freq_medio", 2.0, "medio: 2"),
        ("ej3_freq_alto", 3.0, "alto: 3"),
        ("ej3_rel_bajo", 1.0 / 6.0, "1/6"),
        ("ej3_rel_medio", 2.0 / 6.0, "2/6"),
        ("ej3_rel_alto", 3.0 / 6.0, "3/6"),
        ("ej3_acum_bajo", 1.0, "acumulada hasta bajo: 1"),
        ("ej3_acum_medio", 3.0, "1+2=3"),
        ("ej3_acum_alto", 6.0, "1+2+3=6"),
        ("ej3_suma_horas", 21.0, "Σ horas_estudio"),
        ("ej3_media_horas", 3.5, "21/6"),
        ("ej3_suma_notas", 38.5, "Σ nota"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, esperado, pista in [
        ("ej3_es_muestra", True, "las seis sucursales son una muestra"),
        ("ej3_na_es_cero", False, "NA no es 0"),
        ("ej3_canal_acumulable", False, "canal es nominal, sin acumulada"),
    ]:
        if _como_bool(ns.get(nombre)) is not esperado:
            fallas.append("Revisá " + nombre + ": " + pista + "; es " +
                          ("verdadero" if esperado else "falso") + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: tipos, NA, muestra, "
                        "frecuencias y acumuladas sólo ordinales.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): totales, denominadores, unidades y lectura."""
    nombres = ["ej4_sum_unidades", "ej4_ingreso", "ej4_media_unidades",
               "ej4_terminos_ingreso", "ej4_denominador_unidades",
               "ej4_denominador_canal", "ej4_unidad_suma",
               "ej4_unidad_ingreso", "ej4_unidad_media",
               "ej4_letra_unidades", "ej4_letra_frecuencia",
               "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_sum_unidades", 54.0, "Σ unidades sobre los 5 casos válidos"),
        ("ej4_ingreso", 136.0, "Σ unidad·precio sobre los 5 completos"),
        ("ej4_media_unidades", 10.8, "54/5"),
        ("ej4_denominador_unidades", 5.0, "n_complete para unidades e ingreso"),
        ("ej4_denominador_canal", 6.0, "frecuencias de canal sobre n=6"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej4_terminos_ingreso"),
                      [25.0, 30.0, 24.0, 30.0, 27.0]):
        fallas.append("Revisá ej4_terminos_ingreso: son los aportes "
                      "u·precio de los 5 casos, [25,30,24,30,27].")
    if not _unidad_uds_ok(ns.get("ej4_unidad_suma")):
        fallas.append("Revisá ej4_unidad_suma: unidades vendidas (u).")
    if not _unidad_montos_ok(ns.get("ej4_unidad_ingreso")):
        fallas.append("Revisá ej4_unidad_ingreso: miles de ARS.")
    if not _unidad_uds_ok(ns.get("ej4_unidad_media")):
        fallas.append("Revisá ej4_unidad_media: unidades vendidas por "
                      "sucursal.")
    if not _letra_ok(ns.get("ej4_letra_unidades"), "A"):
        fallas.append("Revisá ej4_letra_unidades: unidades y montos no son "
                      "intercambiables; el ingreso es suma ponderada.")
    if not _letra_ok(ns.get("ej4_letra_frecuencia"), "A"):
        fallas.append("Revisá ej4_letra_frecuencia: canal es nominal, se "
                      "cuenta sobre las 6 filas y no hay acumulada.")
    if not fallas:
        _reportar(True, "Lo automático está bien: totales, denominadores, "
                        "unidades y lectura de frecuencias.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
