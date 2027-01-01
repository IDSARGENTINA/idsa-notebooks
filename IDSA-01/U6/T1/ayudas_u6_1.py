"""Ayudas del notebook U6.1 · Costo y error cuadrático medio (IDSA-01).

Verificadores de residuos, SSE, MSE, RMSE, MAE, pérdida J(c), derivada,
predictor constante óptimo, Var_pob, escala de pérdida, sensibilidad y
límites. Cada verificación orienta y con IDSA_VALIDAR=1 falla si la respuesta
no es correcta. El marcador ___ queda definido para que una celda sin completar
no corte. Las explicaciones se evalúan con los criterios de la solución.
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
    """Ejercicio 1: residuos, SSE y signos en la práctica de predicciones."""
    nombres = ["ej1_n", "ej1_residuos", "ej1_suma_residuos",
               "ej1_media_residuos", "ej1_SSE", "ej1_subestimaciones",
               "ej1_sobreestimaciones", "ej1_positivo_es_subestimacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _constante_ok(ns.get("ej1_n"), 6.0):
        fallas.append("Revisá ej1_n: son 6 días.")
    if not _vector_ok(ns.get("ej1_residuos"), [-2.0, 0.0, 1.0, -1.0, 3.0, -1.0],
                      tol=1e-3):
        fallas.append("Revisá ej1_residuos: y−ŷ en orden D1 a D6.")
    for nombre, esperado, pista in [
        ("ej1_suma_residuos", 0.0, "suma de los seis residuos"),
        ("ej1_media_residuos", 0.0, "suma de residuos/n"),
        ("ej1_SSE", 16.0, "Σ residuos²"),
        ("ej1_subestimaciones", 2.0, "residuos positivos: D3 y D5"),
        ("ej1_sobreestimaciones", 3.0, "residuos negativos: D1, D4 y D6"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej1_positivo_es_subestimacion")) is not True:
        fallas.append("Revisá ej1_positivo_es_subestimacion: e=y−ŷ>0 "
                      "significa que el modelo subestimó; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: residuos, suma, media, "
                        "SSE y lectura de signos.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: MSE, RMSE, MAE y comparación con el predictor constante."""
    nombres = ["ej2_MSE", "ej2_RMSE", "ej2_MAE", "ej2_media_y",
               "ej2_SSE_constante", "ej2_MSE_constante",
               "ej2_MAE_constante", "ej2_constante_tiene_mayor_MSE"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_MSE", 2.6666666667, "SSE/n=16/6"),
        ("ej2_RMSE", 1.6329931619, "√MSE"),
        ("ej2_MAE", 1.3333333333, "media de |residuo|"),
        ("ej2_media_y", 14.1666666667, "media de y, el c constante"),
        ("ej2_SSE_constante", 74.8333333333, "Σ(y−ȳ)² del mismo y"),
        ("ej2_MSE_constante", 12.4722222222, "SSE_constante/n"),
        ("ej2_MAE_constante", 3.1666666667, "media de |y−ȳ|"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej2_constante_tiene_mayor_MSE")) is not True:
        fallas.append("Revisá ej2_constante_tiene_mayor_MSE: 12,47>2,67; "
                      "es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: MSE, RMSE, MAE y "
                        "comparación con el predictor constante.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: J(c) del predictor constante de práctica."""
    nombres = ["ej3_n", "ej3_suma_y", "ej3_media_y", "ej3_SSE_min",
               "ej3_var_pob", "ej3_MSE_min", "ej3_c_opt", "ej3_J10",
               "ej3_derivada_10", "ej3_segunda_derivada"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_n", 6.0, "n=6 observaciones"),
        ("ej3_suma_y", 66.0, "Σy=7+11+9+16+10+13"),
        ("ej3_media_y", 11.0, "Σy/n; también es c*"),
        ("ej3_SSE_min", 50.0, "Σ(y−ȳ)²"),
        ("ej3_var_pob", 8.3333333333, "SSE_min/n; Var_pob con denominador n"),
        ("ej3_MSE_min", 8.3333333333, "J(ȳ)=Var_pob"),
        ("ej3_c_opt", 11.0, "c*=ȳ"),
        ("ej3_J10", 9.3333333333, "MSE(10)=SSE(10)/6"),
        ("ej3_derivada_10", -2.0, "J′(10)=2(10−11)"),
        ("ej3_segunda_derivada", 2.0, "J″(c)=2>0: mínimo"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: J(c), derivadas, c*=ȳ, "
                        "Var_pob y MSE mínimo.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): Cuadra Sur, escala y error grande."""
    nombres = ["ej4_n", "ej4_residuos", "ej4_suma_residuos", "ej4_SSE",
               "ej4_MSE", "ej4_RMSE", "ej4_MAE", "ej4_media_y",
               "ej4_SSE_constante", "ej4_var_pob", "ej4_MSE_min",
               "ej4_c_opt", "ej4_J18", "ej4_derivada_18",
               "ej4_J_mitad_min", "ej4_escala_cambia_c_opt",
               "ej4_sens_SSE", "ej4_sens_MSE", "ej4_sens_RMSE",
               "ej4_sens_MAE", "ej4_sens_MSE_factor",
               "ej4_sens_MAE_factor", "ej4_letra_sensibilidad",
               "ej4_letra_limites", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _constante_ok(ns.get("ej4_n"), 8.0):
        fallas.append("Revisá ej4_n: son 8 días.")
    if not _vector_ok(ns.get("ej4_residuos"),
                      [-1.0, 1.0, -3.0, 2.0, -2.0, 2.0, -2.0, 3.0], tol=1e-3):
        fallas.append("Revisá ej4_residuos: y−ŷ en orden D1 a D8.")
    for nombre, esperado, pista in [
        ("ej4_suma_residuos", 0.0, "suma de los ocho residuos"),
        ("ej4_SSE", 36.0, "Σ residuos²"),
        ("ej4_MSE", 4.5, "SSE/8"),
        ("ej4_RMSE", 2.1213203436, "√MSE"),
        ("ej4_MAE", 2.0, "media de |residuo|"),
        ("ej4_media_y", 19.5, "156/8; c* del predictor constante"),
        ("ej4_SSE_constante", 256.0, "Σ(y−ȳ)²"),
        ("ej4_var_pob", 32.0, "SSE_constante/n"),
        ("ej4_MSE_min", 32.0, "J(ȳ)"),
        ("ej4_c_opt", 19.5, "c*=ȳ, no mediana ni promedio de ŷ"),
        ("ej4_J18", 34.25, "MSE(18)=32+(18−19,5)²"),
        ("ej4_derivada_18", -3.0, "J′(18)=2(18−19,5)"),
        ("ej4_J_mitad_min", 16.0, "½·MSE mínimo; el minimizador sigue19,5"),
        ("ej4_sens_SSE", 108.0, "36−9+81"),
        ("ej4_sens_MSE", 13.5, "108/8"),
        ("ej4_sens_RMSE", 3.6742346142, "√13,5"),
        ("ej4_sens_MAE", 2.75, "22/8"),
        ("ej4_sens_MSE_factor", 3.0, "13,5/4,5"),
        ("ej4_sens_MAE_factor", 1.375, "2,75/2"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej4_escala_cambia_c_opt")) is not False:
        fallas.append("Revisá ej4_escala_cambia_c_opt: multiplicar J por "
                      "una constante positiva no cambia c*; es falso.")
    if not _letra_ok(ns.get("ej4_letra_sensibilidad"), "A"):
        fallas.append("Revisá ej4_letra_sensibilidad: MSE/RMSE castigan más "
                      "el error grande; MAE es más robusta.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "A"):
        fallas.append("Revisá ej4_letra_limites: J no es dinero ni "
                      "probabilidad; la muestra no prueba causalidad ni futuro.")
    if not fallas:
        _reportar(True, "Lo automático está bien: Cuadra Sur, J(c), escala, "
                        "sensibilidad y límites.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
