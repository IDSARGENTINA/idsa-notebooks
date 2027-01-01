"""Ayudas del notebook U4.4 · Asociación: covarianza, correlación y gráficos (IDSA-01).

Verificadores de covarianza muestral y unidades, r de Pearson, r²,
propiedades, r indefinido con variable constante, lectura de scatterplots e
influencia de un punto. Cada verificación orienta y con IDSA_VALIDAR=1 falla
si la respuesta no es correcta. El marcador ___ queda definido para que una
celda sin completar no corte. Las explicaciones no se evalúan.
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


def verificar_ej1(ns):
    """Ejercicio 1: covarianza y desviaciones del dataset propio."""
    nombres = ["ej1_n", "ej1_mx", "ej1_my", "ej1_dx", "ej1_dy",
               "ej1_sum_prod", "ej1_sxy", "ej1_sxx", "ej1_syy",
               "ej1_sx", "ej1_sy", "ej1_direccion",
               "ej1_unidad_sxy", "ej1_unidad_sx", "ej1_unidad_sy"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 6.0, "n=6 pares"),
        ("ej1_mx", 6.0, "media de x=36/6"),
        ("ej1_my", 20.0 / 3.0, "media de y=40/6"),
        ("ej1_sum_prod", 44.0, "Σ(x−x̄)(y−ȳ)"),
        ("ej1_sxy", 8.8, "Σ productos/(n−1)"),
        ("ej1_sxx", 8.4, "Σ(x−x̄)²/(n−1)"),
        ("ej1_syy", 9.8666666667, "Σ(y−ȳ)²/(n−1)"),
        ("ej1_sx", 2.8982753492, "√sxx"),
        ("ej1_sy", 3.1411250638, "√syy"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _vector_ok(ns.get("ej1_dx"), [-4.0, -2.0, -1.0, 1.0, 2.0, 4.0], tol=1e-3):
        fallas.append("Revisá ej1_dx: x−x̄, [-4,-2,-1,1,2,4].")
    if not _vector_ok(ns.get("ej1_dy"),
                      [-11/3, -5/3, -8/3, 4/3, 7/3, 13/3], tol=1e-3):
        fallas.append("Revisá ej1_dy: y−ȳ.")
    if not _direccion_positiva_ok(ns.get("ej1_direccion")):
        fallas.append("Revisá ej1_direccion: sxy es positiva; dirección positiva.")
    if not _unidad_miles2_ok(ns.get("ej1_unidad_sxy")):
        fallas.append("Revisá ej1_unidad_sxy: (miles de ARS)².")
    if not _unidad_montos_ok(ns.get("ej1_unidad_sx")):
        fallas.append("Revisá ej1_unidad_sx: miles de ARS.")
    if not _unidad_montos_ok(ns.get("ej1_unidad_sy")):
        fallas.append("Revisá ej1_unidad_sy: miles de ARS.")
    if not fallas:
        _reportar(True, "Lo automático está bien: medias, desviaciones, "
                        "covarianza, sₓ/sᵧ y unidades.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: r, r² y propiedades en el caso base."""
    nombres = ["ej2_n", "ej2_mx", "ej2_my", "ej2_sxy", "ej2_sx",
               "ej2_sy", "ej2_r", "ej2_r2", "ej2_r_yx", "ej2_r_escala",
               "ej2_sxy_escala", "ej2_r_negativa", "ej2_direccion",
               "ej2_fuerza", "ej2_sy_constante",
               "ej2_r_constante_definido", "ej2_unidad_r",
               "ej2_r_en_rango"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_n", 6.0, "n=6 pares"),
        ("ej2_mx", 3.5, "media de publicidad"),
        ("ej2_my", 29.0 / 6.0, "media de ventas"),
        ("ej2_sxy", 3.5, "covarianza muestral"),
        ("ej2_sx", 1.8708286934, "sₓ"),
        ("ej2_sy", 2.0412414523, "sᵧ"),
        ("ej2_r", 0.9165151390, "r de Pearson"),
        ("ej2_r2", 0.84, "r²"),
        ("ej2_r_yx", 0.9165151390, "r(y,x)"),
        ("ej2_r_escala", 0.9165151390, "r tras x→2x+1"),
        ("ej2_sxy_escala", 7.0, "sxy tras x→2x+1"),
        ("ej2_r_negativa", -0.9165151390, "r tras x→−x"),
        ("ej2_sy_constante", 0.0, "sᵧ si y=(2,2,2,2)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _direccion_positiva_ok(ns.get("ej2_direccion")):
        fallas.append("Revisá ej2_direccion: r positivo, dirección positiva.")
    if not _fuerza_fuerte_ok(ns.get("ej2_fuerza")):
        fallas.append("Revisá ej2_fuerza: |r|≈0,92 sugiere asociación lineal "
                      "fuerte.")
    if _como_bool(ns.get("ej2_r_constante_definido")) is not False:
        fallas.append("Revisá ej2_r_constante_definido: si sᵧ=0, r no está "
                      "definido; es falso.")
    if _como_bool(ns.get("ej2_r_en_rango")) is not True:
        fallas.append("Revisá ej2_r_en_rango: −1≤r≤1; es verdadero.")
    if not _adimensional_ok(ns.get("ej2_unidad_r")):
        fallas.append("Revisá ej2_unidad_r: r es adimensional.")
    if not fallas:
        _reportar(True, "Lo automático está bien: r, r², simetría, "
                        "transformaciones, signo y r indefinido.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: leer cuatro patrones de scatterplots."""
    nombres = ["ej3_panel_lineal", "ej3_panel_curva", "ej3_panel_grupos",
               "ej3_panel_atipico", "ej3_curva_relacion_fuerte",
               "ej3_curva_r_cero", "ej3_basta_r_sin_grafico",
               "ej3_un_punto_cambia_r"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperada, pista in [
        ("ej3_panel_lineal", "I", "panel lineal positivo"),
        ("ej3_panel_curva", "II", "panel curvo en U"),
        ("ej3_panel_grupos", "III", "panel con dos conglomerados"),
        ("ej3_panel_atipico", "IV", "panel con punto alejado"),
    ]:
        if not _letra_ok(ns.get(nombre), esperada):
            fallas.append("Revisá " + nombre + ": es el panel " + esperada +
                          " (" + pista + ").")
    for nombre, esperado, pista in [
        ("ej3_curva_relacion_fuerte", True, "la curva es una relación fuerte"),
        ("ej3_curva_r_cero", True, "r≈0 en la curva simétrica"),
        ("ej3_basta_r_sin_grafico", False, "mirar el gráfico es necesario"),
        ("ej3_un_punto_cambia_r", True, "un punto alejado puede cambiar r"),
    ]:
        if _como_bool(ns.get(nombre)) is not esperado:
            fallas.append("Revisá " + nombre + ": " + pista + "; es " +
                          ("verdadero" if esperado else "falso") + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: lectura de los cuatro "
                        "paneles y límites de r.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): registro añadido y práctica horas–puntaje."""
    nombres = ["ej4_n_con", "ej4_mx_con", "ej4_my_con", "ej4_sxy_con",
               "ej4_sx_con", "ej4_sy_con", "ej4_r_con", "ej4_r2_con",
               "ej4_delta_r", "ej4_delta_r2", "ej4_es_atipico",
               "ej4_es_influyente", "ej4_error_comprobado",
               "ej4_prac_n", "ej4_prac_mx", "ej4_prac_my",
               "ej4_prac_sxy", "ej4_prac_sx", "ej4_prac_sy",
               "ej4_prac_r", "ej4_prac_r2", "ej4_unidad_sxy_prac",
               "ej4_unidad_sx_prac", "ej4_unidad_sy_prac", "ej4_unidad_r",
               "ej4_unidad_sxy_caso", "ej4_letra_influencia",
               "ej4_letra_limites", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    numeric = [
        ("ej4_n_con", 7.0, "n=7 con el registro"),
        ("ej4_mx_con", 31.0 / 7.0, "media de x con (10,1)"),
        ("ej4_my_con", 30.0 / 7.0, "media de y con (10,1)"),
        ("ej4_sxy_con", -0.6428571429, "sxy con (10,1)"),
        ("ej4_sx_con", 2.9920529662, "sₓ con (10,1)"),
        ("ej4_sy_con", 2.3603873774, "sᵧ con (10,1)"),
        ("ej4_r_con", -0.0910252568, "r con (10,1)"),
        ("ej4_r2_con", 0.0082855974, "r² con (10,1)"),
        ("ej4_delta_r", -1.0075403958, "r con punto − r base"),
        ("ej4_delta_r2", -0.8317144026, "r² con punto − r² base"),
        ("ej4_prac_n", 7.0, "n=7 estudiantes"),
        ("ej4_prac_mx", 4.0, "media de horas"),
        ("ej4_prac_my", 60.0 / 7.0, "media de puntaje"),
        ("ej4_prac_sxy", 8.8333333333, "sxy de la práctica"),
        ("ej4_prac_sx", 2.1602468995, "sₓ de la práctica"),
        ("ej4_prac_sy", 4.1173269183, "sᵧ de la práctica"),
        ("ej4_prac_r", 0.9931294879, "r de la práctica"),
        ("ej4_prac_r2", 0.9863061798, "r² de la práctica"),
    ]
    for nombre, esperado, pista in numeric:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    for nombre, esperado, pista in [
        ("ej4_es_atipico", True, "el registro se aleja del patrón"),
        ("ej4_es_influyente", True, "al añadirlo cambia mucho r y r²"),
        ("ej4_error_comprobado", False, "no es un error comprobado"),
    ]:
        if _como_bool(ns.get(nombre)) is not esperado:
            fallas.append("Revisá " + nombre + ": " + pista + "; es " +
                          ("verdadero" if esperado else "falso") + ".")
    if not _unidad_horas_puntos_ok(ns.get("ej4_unidad_sxy_prac")):
        fallas.append("Revisá ej4_unidad_sxy_prac: horas·puntos.")
    if not _unidad_horas_ok(ns.get("ej4_unidad_sx_prac")):
        fallas.append("Revisá ej4_unidad_sx_prac: horas.")
    if not _unidad_puntos_ok(ns.get("ej4_unidad_sy_prac")):
        fallas.append("Revisá ej4_unidad_sy_prac: puntos.")
    if not _adimensional_ok(ns.get("ej4_unidad_r")):
        fallas.append("Revisá ej4_unidad_r: r es adimensional.")
    if not _unidad_miles2_ok(ns.get("ej4_unidad_sxy_caso")):
        fallas.append("Revisá ej4_unidad_sxy_caso: (miles de ARS)².")
    if not _letra_ok(ns.get("ej4_letra_influencia"), "A"):
        fallas.append("Revisá ej4_letra_influencia: el registro es atípico e "
                      "influyente; se investiga, no se borra sin criterio.")
    if not _letra_ok(ns.get("ej4_letra_limites"), "A"):
        fallas.append("Revisá ej4_letra_limites: r no prueba causalidad, "
                      "r=0 no implica independencia y r² no es probabilidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: influencia, práctica, "
                        "unidades y límites de r y r².", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
