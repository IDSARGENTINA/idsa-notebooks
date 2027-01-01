"""Ayudas del notebook U4.3 · Dispersión y posición (IDSA-01).

Verificadores de rango, desviaciones, SS, varianza y desviación estándar
muestral, valores hipotéticos de población, cuartiles con la convención de
mitades, IQR, cercas, bigotes, atípicos candidatos, comparación A/B y CV.
Cada verificación orienta y con IDSA_VALIDAR=1 falla si la respuesta no es
correcta. El marcador ___ queda definido para que una celda sin completar no
corte. Las explicaciones escritas no se evalúan.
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


def verificar_ej1(ns):
    """Ejercicio 1: rango, SS, s²/s y σ²/σ hipotético para v."""
    nombres = ["ej1_n", "ej1_media", "ej1_rango", "ej1_desv",
               "ej1_suma_desv", "ej1_SS", "ej1_s2", "ej1_s",
               "ej1_sigma2_hip", "ej1_sigma_hip", "ej1_den_s",
               "ej1_den_sigma", "ej1_unidad_s2", "ej1_unidad_s"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 5.0, "n=5"),
        ("ej1_media", 5.0, "Σv/n=25/5"),
        ("ej1_rango", 7.0, "máximo−mínimo=9−2"),
        ("ej1_suma_desv", 0.0, "las desviaciones suman 0"),
        ("ej1_SS", 30.0, "Σ(v−x̄)²"),
        ("ej1_s2", 7.5, "s²=SS/(n−1)"),
        ("ej1_s", 30.0 ** 0.5 / 2.0, "s=√s²"),
        ("ej1_sigma2_hip", 6.0, "SS/N, sólo si v fuera población"),
        ("ej1_sigma_hip", 6.0 ** 0.5, "σ=√σ², hipotético"),
        ("ej1_den_s", 4.0, "n−1=4 para la muestra"),
        ("ej1_den_sigma", 5.0, "N=5 en el supuesto de población"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej1_desv"), [-3.0, -2.0, 0.0, 1.0, 4.0]):
        fallas.append("Revisá ej1_desv: v−x̄, [-3,-2,0,1,4].")
    if not _unidad_miles2_ok(ns.get("ej1_unidad_s2")):
        fallas.append("Revisá ej1_unidad_s2: miles de ARS al cuadrado.")
    if not _unidad_montos_ok(ns.get("ej1_unidad_s")):
        fallas.append("Revisá ej1_unidad_s: miles de ARS.")
    if not fallas:
        _reportar(True, "Lo automático está bien: rango, desviaciones, SS, "
                        "s²/s y σ²/σ hipotético.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: dispersión del caso y reemplazo 85→31."""
    nombres = ["ej2_n", "ej2_media", "ej2_rango", "ej2_SS", "ej2_s2",
               "ej2_s", "ej2_sigma2_hip", "ej2_sigma_hip", "ej2_den_s",
               "ej2_es_muestra", "ej2_alt_media", "ej2_alt_rango",
               "ej2_alt_SS", "ej2_alt_s2", "ej2_alt_s",
               "ej2_alt_sigma2_hip", "ej2_alt_sigma_hip"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_n", 7.0, "n=7 facturas"),
        ("ej2_media", 230.0 / 7.0, "230/7"),
        ("ej2_rango", 67.0, "85−18"),
        ("ej2_SS", 3268.8571428571, "Σ(x−x̄)² del caso"),
        ("ej2_s2", 544.8095238095, "SS/(n−1)"),
        ("ej2_s", 23.3411551516, "√s²"),
        ("ej2_sigma2_hip", 466.9795918367, "SS/N hipotético"),
        ("ej2_sigma_hip", 21.6097105912, "√σ² hipotético"),
        ("ej2_den_s", 6.0, "n−1=6 para la muestra"),
        ("ej2_alt_media", 176.0 / 7.0, "media con 31"),
        ("ej2_alt_rango", 13.0, "31−18"),
        ("ej2_alt_SS", 136.8571428571, "Σ(x−x̄)² con 31"),
        ("ej2_alt_s2", 22.8095238095, "SS/(n−1) con 31"),
        ("ej2_alt_s", 4.7759317216, "√s² con 31"),
        ("ej2_alt_sigma2_hip", 19.5510204082, "SS/N hipotético con 31"),
        ("ej2_alt_sigma_hip", 4.4216535830, "√σ² hipotético con 31"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej2_es_muestra")) is not True:
        fallas.append("Revisá ej2_es_muestra: el caso es una muestra; es "
                      "verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: rango, SS, s²/s, σ²/σ "
                        "hipotético y reemplazo.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: cuartiles por mitades, IQR, cercas, bigotes y atípicos."""
    nombres = ["ej3_Q1", "ej3_Q2", "ej3_Q3", "ej3_IQR", "ej3_cerca_inf",
               "ej3_cerca_sup", "ej3_atipicos", "ej3_bigote_inf",
               "ej3_bigote_sup", "ej3_cinco", "ej3_excluye_central",
               "ej3_alt_bigote_sup", "ej3_alt_atipicos"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_Q1", 22.0, "Q1=mediana de la mitad inferior"),
        ("ej3_Q2", 25.0, "Q2=mediana=25"),
        ("ej3_Q3", 30.0, "Q3=mediana de la mitad superior"),
        ("ej3_IQR", 8.0, "Q3−Q1"),
        ("ej3_cerca_inf", 10.0, "Q1−1,5·IQR"),
        ("ej3_cerca_sup", 42.0, "Q3+1,5·IQR"),
        ("ej3_bigote_inf", 18.0, "menor dato dentro de las cercas"),
        ("ej3_bigote_sup", 30.0, "mayor dato dentro de las cercas"),
        ("ej3_alt_bigote_sup", 31.0, "bigote superior con 31"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej3_atipicos"), [85.0]):
        fallas.append("Revisá ej3_atipicos: sólo 85 queda fuera de las "
                      "cercas.")
    if not _vector_ok(ns.get("ej3_alt_atipicos"), []):
        fallas.append("Revisá ej3_alt_atipicos: con 31 nadie queda fuera; [].")
    if not _vector_ok(ns.get("ej3_cinco"),
                      [18.0, 22.0, 25.0, 30.0, 85.0]):
        fallas.append("Revisá ej3_cinco: mínimo, Q1, mediana, Q3 y máximo.")
    if _como_bool(ns.get("ej3_excluye_central")) is not True:
        fallas.append("Revisá ej3_excluye_central: con n impar la convención "
                      "excluye la mediana de las mitades; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: cuartiles, IQR, cercas, "
                        "bigotes y atípico candidato.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): A y B, comparación y CV."""
    nombres = ["ej4_n", "ej4_A_media", "ej4_B_media",
               "ej4_diferencia_medias", "ej4_A_rango", "ej4_B_rango",
               "ej4_A_SS", "ej4_B_SS", "ej4_A_s2", "ej4_B_s2",
               "ej4_A_s", "ej4_B_s", "ej4_A_cinco", "ej4_B_cinco",
               "ej4_A_IQR", "ej4_B_IQR", "ej4_A_cerca_inf",
               "ej4_A_cerca_sup", "ej4_B_cerca_inf", "ej4_B_cerca_sup",
               "ej4_A_atipicos", "ej4_B_atipicos", "ej4_A_bigotes",
               "ej4_B_bigotes", "ej4_s_B_mayor", "ej4_cv_A", "ej4_cv_B",
               "ej4_cv_B_mayor", "ej4_unidad_s2", "ej4_unidad_s",
               "ej4_unidad_cv", "ej4_letra_boxplot",
               "ej4_letra_comparacion", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    numeric = [
        ("ej4_n", 8.0, "n=8 en cada línea"),
        ("ej4_A_media", 15.0, "media A"),
        ("ej4_B_media", 15.0, "media B"),
        ("ej4_diferencia_medias", 0.0, "media B − media A"),
        ("ej4_A_rango", 6.0, "rango A=18−12"),
        ("ej4_B_rango", 10.0, "rango B=20−10"),
        ("ej4_A_SS", 28.0, "SS de A"),
        ("ej4_B_SS", 92.0, "SS de B"),
        ("ej4_A_s2", 4.0, "s² de A=28/7"),
        ("ej4_B_s2", 13.1428571429, "s² de B=92/7"),
        ("ej4_A_s", 2.0, "s de A=√4"),
        ("ej4_B_s", 3.6253078687, "s de B"),
        ("ej4_A_IQR", 3.0, "Q3−Q1 de A"),
        ("ej4_B_IQR", 6.0, "Q3−Q1 de B"),
        ("ej4_A_cerca_inf", 9.0, "Q1−1,5·IQR de A"),
        ("ej4_A_cerca_sup", 21.0, "Q3+1,5·IQR de A"),
        ("ej4_B_cerca_inf", 3.0, "Q1−1,5·IQR de B"),
        ("ej4_B_cerca_sup", 27.0, "Q3+1,5·IQR de B"),
        ("ej4_cv_A", 13.3333333333, "s/x̄·100 de A"),
        ("ej4_cv_B", 24.1687191247, "s/x̄·100 de B"),
    ]
    for nombre, esperado, pista in numeric:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, esperado, pista in [
        ("ej4_A_cinco", [12.0, 13.5, 15.0, 16.5, 18.0],
         "mínimo, Q1, mediana, Q3, máximo de A"),
        ("ej4_B_cinco", [10.0, 12.0, 15.0, 18.0, 20.0],
         "mínimo, Q1, mediana, Q3, máximo de B"),
        ("ej4_A_atipicos", [], "A no tiene valores fuera de cercas"),
        ("ej4_B_atipicos", [], "B no tiene valores fuera de cercas"),
        ("ej4_A_bigotes", [12.0, 18.0], "bigotes inferior y superior de A"),
        ("ej4_B_bigotes", [10.0, 20.0], "bigotes inferior y superior de B"),
    ]:
        if not _vector_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, pista in [
        ("ej4_s_B_mayor", "B tiene mayor s que A"),
        ("ej4_cv_B_mayor", "B tiene mayor CV que A"),
    ]:
        if _como_bool(ns.get(nombre)) is not True:
            fallas.append("Revisá " + nombre + ": " + pista + "; es "
                          "verdadero.")
    if not _unidad_min2_ok(ns.get("ej4_unidad_s2")):
        fallas.append("Revisá ej4_unidad_s2: minutos al cuadrado.")
    if not _unidad_min_ok(ns.get("ej4_unidad_s")):
        fallas.append("Revisá ej4_unidad_s: minutos.")
    if not _unidad_cv_ok(ns.get("ej4_unidad_cv")):
        fallas.append("Revisá ej4_unidad_cv: porcentaje (adimensional).")
    if not _letra_ok(ns.get("ej4_letra_boxplot"), "A"):
        fallas.append("Revisá ej4_letra_boxplot: la caja va de Q1 a Q3, los "
                      "bigotes no llegan al 85 y el candidato se investiga.")
    if not _letra_ok(ns.get("ej4_letra_comparacion"), "A"):
        fallas.append("Revisá ej4_letra_comparacion: misma media no es misma "
                      "dispersión; el CV exige escala de razón y positivos.")
    if not fallas:
        _reportar(True, "Lo automático está bien: A/B, cuartiles, bigotes, "
                        "CV, unidades e interpretación.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
