"""Ayudas del notebook U6.2 · Mínimos cuadrados (IDSA-01).

Verificadores de Sxx/Sxy, beta1/beta0, vector de predicciones, recta por
el centroide, condicion Sxx=0, residuos, SSE/MSE/RMSE/MAE, SST, R2,
extremo S7 y extrapolacion. Con IDSA_VALIDAR=1 falla si la respuesta es
incorrecta; ___ queda definido para que una celda incompleta no corte.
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
    """Ejercicio 1: totales, centros, Sxx y Sxy de la práctica."""
    nombres = ["ej1_n", "ej1_suma_x", "ej1_suma_y", "ej1_suma_x2",
               "ej1_suma_y2", "ej1_suma_xy", "ej1_xbar", "ej1_ybar",
               "ej1_Sxx", "ej1_Sxy"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 5.0, "cinco equipos"),
        ("ej1_suma_x", 15.0, "1+2+3+4+5"),
        ("ej1_suma_y", 80.0, "13+12+16+20+19"),
        ("ej1_suma_x2", 55.0, "Σx²"),
        ("ej1_suma_y2", 1330.0, "Σy²"),
        ("ej1_suma_xy", 260.0, "Σxy"),
        ("ej1_xbar", 3.0, "Σx/n"),
        ("ej1_ybar", 16.0, "Σy/n"),
        ("ej1_Sxx", 10.0, "Σ(x−x̄)²"),
        ("ej1_Sxy", 20.0, "Σ(x−x̄)(y−ȳ)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: totales, centros, Sxx y "
                        "Sxy de la práctica.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: pendiente, intercepto, recta y centroide."""
    nombres = ["ej2_beta1", "ej2_beta0", "ej2_yhat", "ej2_yhat_xbar",
               "ej2_pasa_por_medias", "ej2_pred_x6",
               "ej2_sxx_cero_hay_pendiente_unica"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_beta1", 2.0, "Sxy/Sxx=20/10"),
        ("ej2_beta0", 10.0, "ȳ−β̂₁x̄=16−2·3"),
        ("ej2_yhat_xbar", 16.0, "la recta en x̄ debe dar ȳ"),
        ("ej2_pred_x6", 22.0, "β̂₀+β̂₁·6"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej2_yhat"), [12.0, 14.0, 16.0, 18.0, 20.0], tol=1e-3):
        fallas.append("Revisá ej2_yhat: β̂₀+β̂₁x para x=1 a5.")
    if _como_bool(ns.get("ej2_pasa_por_medias")) is not True:
        fallas.append("Revisá ej2_pasa_por_medias: ŷ(x̄)=ȳ; es verdadero.")
    if _como_bool(ns.get("ej2_sxx_cero_hay_pendiente_unica")) is not False:
        fallas.append("Revisá ej2_sxx_cero_hay_pendiente_unica: si x es "
                      "constante, Sxx=0 y no hay pendiente única; es falso.")
    if not fallas:
        _reportar(True, "Lo automático está bien: β̂₁, β̂₀, recta, centroide, "
                        "x=6 y condición Sxx=0.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: residuos y bondad del ajuste de la práctica."""
    nombres = ["ej3_residuos", "ej3_suma_residuos", "ej3_SSE", "ej3_MSE",
               "ej3_RMSE", "ej3_MAE", "ej3_SST", "ej3_R2"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _vector_ok(ns.get("ej3_residuos"), [1.0, -2.0, 0.0, 2.0, -1.0], tol=1e-3):
        fallas.append("Revisá ej3_residuos: e=y−ŷ en orden x=1 a5.")
    for nombre, esperado, pista in [
        ("ej3_suma_residuos", 0.0, "suma de los cinco residuos"),
        ("ej3_SSE", 10.0, "Σe²"),
        ("ej3_MSE", 2.0, "SSE/5"),
        ("ej3_RMSE", 1.4142135624, "√MSE"),
        ("ej3_MAE", 1.2, "Σ|e|/5"),
        ("ej3_SST", 50.0, "Σ(y−ȳ)²"),
        ("ej3_R2", 0.8, "1−SSE/SST"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: residuos, SSE, MSE, "
                        "RMSE, MAE, SST y R² de la práctica.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: Cuadra Sur, ajuste, S7, extrapolación y límites."""
    nombres = ["ej4_n", "ej4_suma_x", "ej4_suma_y", "ej4_suma_x2",
               "ej4_suma_y2", "ej4_suma_xy", "ej4_xbar", "ej4_ybar",
               "ej4_Sxx", "ej4_Sxy", "ej4_beta0", "ej4_beta1",
               "ej4_yhat", "ej4_residuos", "ej4_suma_residuos",
               "ej4_SSE", "ej4_MSE", "ej4_RMSE", "ej4_MAE", "ej4_SST",
               "ej4_R2", "ej4_pred_x7", "ej4_S7_en_ajuste",
               "ej4_x7_es_extrapolacion", "ej4_letra_modelo",
               "ej4_letra_limites", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_n", 6.0, "seis sucursales base"),
        ("ej4_suma_x", 21.0, "Σx=1+2+3+4+5+6"),
        ("ej4_suma_y", 29.0, "Σy=2+4+5+4+6+8"),
        ("ej4_suma_x2", 91.0, "Σx²"),
        ("ej4_suma_y2", 161.0, "Σy²"),
        ("ej4_suma_xy", 119.0, "Σxy"),
        ("ej4_xbar", 3.5, "21/6"),
        ("ej4_ybar", 29/6, "29/6"),
        ("ej4_Sxx", 17.5, "Σx²−(Σx)²/6"),
        ("ej4_Sxy", 17.5, "Σxy−(Σx)(Σy)/6"),
        ("ej4_beta0", 4/3, "ȳ−β̂₁x̄"),
        ("ej4_beta1", 1.0, "Sxy/Sxx"),
        ("ej4_suma_residuos", 0.0, "suma de los seis residuos"),
        ("ej4_SSE", 10/3, "Σe²"),
        ("ej4_MSE", 5/9, "SSE/6"),
        ("ej4_RMSE", 0.7453559925, "√MSE"),
        ("ej4_MAE", 2/3, "Σ|e|/6"),
        ("ej4_SST", 125/6, "Σ(y−ȳ)²"),
        ("ej4_R2", 0.84, "1−SSE/SST"),
        ("ej4_pred_x7", 25/3, "4/3+7"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej4_yhat"),
                      [7/3, 10/3, 13/3, 16/3, 19/3, 22/3], tol=1e-3):
        fallas.append("Revisá ej4_yhat: 4/3+x para x=1 a6.")
    if not _vector_ok(ns.get("ej4_residuos"),
                      [-1/3, 2/3, 2/3, -4/3, -1/3, 2/3], tol=1e-3):
        fallas.append("Revisá ej4_residuos: e=y−ŷ en orden S1 a S6.")
    if _como_bool(ns.get("ej4_S7_en_ajuste")) is not False:
        fallas.append("Revisá ej4_S7_en_ajuste: S7=(10,1) queda fuera del "
                      "ajuste base; es falso.")
    if _como_bool(ns.get("ej4_x7_es_extrapolacion")) is not True:
        fallas.append("Revisá ej4_x7_es_extrapolacion: x=7 está fuera de "
                      "1–6; es verdadero.")
    if not _letra_ok(ns.get("ej4_letra_modelo"), "B"):
        fallas.append("Revisá ej4_letra_modelo: β̂₁ y β̂₀ tienen unidades; "
                      "β̂₀ en x=0 es extrapolado; R² no es probabilidad.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "C"):
        fallas.append("Revisá ej4_letra_limites: S7 fuera sin reajustar; "
                      "x=7 es extrapolación; un extremo puede cambiar la recta.")
    if not fallas:
        _reportar(True, "Lo automático está bien: Cuadra Sur, recta, "
                        "residuos, ajuste, S7, extrapolación y límites.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
