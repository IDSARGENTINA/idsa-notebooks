"""Ayudas del notebook U5.1 · Probabilidad condicional y regla de Bayes (IDSA-01).

Verificadores de tablas de contingencia, marginales, conjunta, unión y complemento,
probabilidad condicional, independencia vs disjunción, regla multiplicativa,
probabilidad total, Bayes, frecuencias naturales, prevalencia, comparación de
condicionales y lectura de decisiones. Cada verificación orienta y con
IDSA_VALIDAR=1 falla si la respuesta no es correcta. El marcador ___ queda
definido para que una celda sin completar no corte. Las explicaciones no se
evalúan automáticamente.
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
    """Ejercicio 1: totales, marginales, conjunta, unión y complemento."""
    nombres = ["ej1_n", "ej1_total_A", "ej1_total_B", "ej1_total_Ac",
               "ej1_total_Bc", "ej1_AB", "ej1_ABc", "ej1_AcB", "ej1_AcBc",
               "ej1_pA", "ej1_pB", "ej1_pAc", "ej1_pBc", "ej1_pAB",
               "ej1_pA_union_B", "ej1_p_complemento_union"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 200.0, "n=200"),
        ("ej1_total_A", 60.0, "total fila A=48+12"),
        ("ej1_total_B", 120.0, "total columna B=48+72"),
        ("ej1_total_Ac", 140.0, "total fila Aᶜ=72+68"),
        ("ej1_total_Bc", 80.0, "total columna Bᶜ=12+68"),
        ("ej1_AB", 48.0, "celda A∩B=48"),
        ("ej1_ABc", 12.0, "celda A∩Bᶜ=12"),
        ("ej1_AcB", 72.0, "celda Aᶜ∩B=72"),
        ("ej1_AcBc", 68.0, "celda Aᶜ∩Bᶜ=68"),
        ("ej1_pA", 0.3, "60/200"),
        ("ej1_pB", 0.6, "120/200"),
        ("ej1_pAc", 0.7, "140/200"),
        ("ej1_pBc", 0.4, "80/200"),
        ("ej1_pAB", 0.24, "48/200"),
        ("ej1_pA_union_B", 0.66, "P(A)+P(B)−P(A∩B)"),
        ("ej1_p_complemento_union", 0.34, "1−P(A∪B)=68/200"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: totales, marginales, "
                        "conjunta, unión y complemento.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: condicionales, independencia, disjunción y multiplicativa."""
    nombres = ["ej2_pA_dado_B", "ej2_pB_dado_A", "ej2_pA_dado_Bc",
               "ej2_pB_dado_Ac", "ej2_pAc_dado_B", "ej2_joint_desde_B",
               "ej2_joint_desde_A", "ej2_pA_por_pB", "ej2_independientes",
               "ej2_disjuntos", "ej2_joint_si_indep",
               "ej2_union_si_disjuntos"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej2_pA_dado_B", 0.4, "48/120"),
        ("ej2_pB_dado_A", 0.8, "48/60"),
        ("ej2_pA_dado_Bc", 0.15, "12/80"),
        ("ej2_pB_dado_Ac", 72.0 / 140.0, "72/140"),
        ("ej2_pAc_dado_B", 72.0 / 120.0, "72/120"),
        ("ej2_joint_desde_B", 0.24, "P(B)·P(A|B)=0,60·0,40"),
        ("ej2_joint_desde_A", 0.24, "P(A)·P(B|A)=0,30·0,80"),
        ("ej2_pA_por_pB", 0.18, "P(A)·P(B)=0,30·0,60"),
        ("ej2_joint_si_indep", 0.18, "P(A)P(B) si fueran independientes"),
        ("ej2_union_si_disjuntos", 0.9, "P(A)+P(B) si fueran disjuntos"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej2_independientes")) is not False:
        fallas.append("Revisá ej2_independientes: P(A|B)=0,40≠0,30; es falso.")
    if _como_bool(ns.get("ej2_disjuntos")) is not False:
        fallas.append("Revisá ej2_disjuntos: P(A∩B)=0,24>0; es falso.")
    if not fallas:
        _reportar(True, "Lo automático está bien: condicionales, "
                        "independencia, disjunción y multiplicativa.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: prevalencia, probabilidad total, Bayes y naturales."""
    nombres = ["ej3_n", "ej3_pF", "ej3_pFc", "ej3_pA_dado_F",
               "ej3_pA_dado_Fc", "ej3_pF_y_A", "ej3_pFc_y_A", "ej3_pA",
               "ej3_pAc", "ej3_pF_dado_A", "ej3_pF_dado_Ac",
               "ej3_pFc_dado_Ac", "ej3_frec_F_y_A", "ej3_frec_F_y_Ac",
               "ej3_frec_Fc_y_A", "ej3_frec_Fc_y_Ac",
               "ej3_total_alertas", "ej3_total_no_alertas"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_n", 10000.0, "n=10.000 pedidos"),
        ("ej3_pF", 0.02, "prevalencia 200/10.000"),
        ("ej3_pFc", 0.98, "1−P(F)"),
        ("ej3_pA_dado_F", 0.9, "sensibilidad 180/200"),
        ("ej3_pA_dado_Fc", 0.08, "falsos positivos 784/9.800"),
        ("ej3_pF_y_A", 0.018, "180/10.000"),
        ("ej3_pFc_y_A", 0.0784, "784/10.000"),
        ("ej3_pA", 0.0964, "964/10.000"),
        ("ej3_pAc", 0.9036, "9.036/10.000"),
        ("ej3_pF_dado_A", 0.1867219917, "180/964"),
        ("ej3_pF_dado_Ac", 0.0022133687, "20/9.036"),
        ("ej3_pFc_dado_Ac", 0.9977866313, "9.016/9.036"),
        ("ej3_frec_F_y_A", 180.0, "fraude y alerta"),
        ("ej3_frec_F_y_Ac", 20.0, "fraude y no alerta"),
        ("ej3_frec_Fc_y_A", 784.0, "legítimo y alerta"),
        ("ej3_frec_Fc_y_Ac", 9016.0, "legítimo y no alerta"),
        ("ej3_total_alertas", 964.0, "180+784"),
        ("ej3_total_no_alertas", 9036.0, "20+9.016"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: prevalencia, probabilidad "
                        "total, Bayes y frecuencias naturales.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): auditoría, prevalencia alternativa y lectura."""
    nombres = ["ej4_n_aud", "ej4_pE", "ej4_pA", "ej4_pA_dado_E",
               "ej4_pA_dado_Ec", "ej4_pE_y_A", "ej4_pEc_y_A",
               "ej4_pE_dado_A", "ej4_pE_dado_Ac", "ej4_pEc_dado_Ac",
               "ej4_total_alertas", "ej4_total_no_alertas",
               "ej4_alertas_error", "ej4_alertas_correcta",
               "ej4_no_alertas_error", "ej4_no_alertas_correcta",
               "ej4_pF_alt", "ej4_pA_alt", "ej4_pF_dado_A_alt",
               "ej4_sensibilidad_es_vp", "ej4_letra_invertir",
               "ej4_letra_decision", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej4_n_aud", 10000.0, "n=10.000 facturas"),
        ("ej4_pE", 0.05, "prevalencia de error 500/10.000"),
        ("ej4_pA", 0.135, "1.350/10.000"),
        ("ej4_pA_dado_E", 0.8, "sensibilidad 400/500"),
        ("ej4_pA_dado_Ec", 0.1, "falsos positivos 950/9.500"),
        ("ej4_pE_y_A", 0.04, "400/10.000"),
        ("ej4_pEc_y_A", 0.095, "950/10.000"),
        ("ej4_pE_dado_A", 0.2962962963, "400/1.350=8/27"),
        ("ej4_pE_dado_Ac", 0.0115606936, "100/8.650"),
        ("ej4_pEc_dado_Ac", 0.9884393064, "8.550/8.650"),
        ("ej4_total_alertas", 1350.0, "400+950"),
        ("ej4_total_no_alertas", 8650.0, "100+8.550"),
        ("ej4_alertas_error", 400.0, "error y alerta"),
        ("ej4_alertas_correcta", 950.0, "correcta y alerta"),
        ("ej4_no_alertas_error", 100.0, "error y no alerta"),
        ("ej4_no_alertas_correcta", 8550.0, "correcta y no alerta"),
        ("ej4_pF_alt", 0.1, "prevalencia hipotética 0,10"),
        ("ej4_pA_alt", 0.162, "0,90·0,10+0,08·0,90"),
        ("ej4_pF_dado_A_alt", 0.5555555556, "0,09/0,162"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if _como_bool(ns.get("ej4_sensibilidad_es_vp")) is not False:
        fallas.append("Revisá ej4_sensibilidad_es_vp: P(A|F) y P(F|A) no son "
                      "iguales; es falso.")
    if not _letra_ok(ns.get("ej4_letra_invertir"), "A"):
        fallas.append("Revisá ej4_letra_invertir: sensibilidad y valor "
                      "predictivo no son intercambiables.")
    if not _letra_ok(ns.get("ej4_letra_decision"), "A"):
        fallas.append("Revisá ej4_letra_decision: revisar alertas no prueba "
                      "culpabilidad ni causalidad.")
    if not fallas:
        _reportar(True, "Lo automático está bien: auditoría, prevalencia "
                        "alternativa, comparación y decisión.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
