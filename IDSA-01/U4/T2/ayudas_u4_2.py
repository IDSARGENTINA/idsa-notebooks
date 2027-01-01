"""Ayudas del notebook U4.2 · Tendencia central y forma (IDSA-01).

Verificadores de media, media ponderada, media desde frecuencias, mediana,
moda, multimodalidad, forma y sensibilidad al reemplazar un extremo. Cada
verificación imprime una orientación y, con IDSA_VALIDAR=1, falla si la
respuesta no es correcta. El marcador ___ queda definido para que una celda
sin completar no corte con NameError. Las explicaciones no se evalúan.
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


def verificar_ej1(ns):
    """Ejercicio 1: media, desviaciones y media ponderada de t."""
    nombres = ["ej1_n", "ej1_suma_t", "ej1_media_t", "ej1_suma_desv",
               "ej1_suma_w", "ej1_suma_wt", "ej1_media_ponderada"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej1_n", 4.0, "n=4"),
        ("ej1_suma_t", 30.0, "Σtᵢ=4+6+9+11"),
        ("ej1_media_t", 7.5, "x̄=30/4"),
        ("ej1_suma_desv", 0.0, "Σ(tᵢ−x̄)=0"),
        ("ej1_suma_w", 6.0, "Σwᵢ=1+2+1+2"),
        ("ej1_suma_wt", 47.0, "Σwᵢtᵢ"),
        ("ej1_media_ponderada", 47.0 / 6.0, "Σwᵢtᵢ/Σwᵢ"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not fallas:
        _reportar(True, "Lo automático está bien: media, Σ de desviaciones "
                        "y media ponderada.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: media desde una tabla de intervalos y clase modal."""
    nombres = ["ej2_marcas", "ej2_n", "ej2_suma_fm", "ej2_media_aprox",
               "ej2_clase_modal", "ej2_frec_modal", "ej2_es_aproximada"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    if not _vector_ok(ns.get("ej2_marcas"), [5.0, 15.0, 25.0, 35.0, 45.0]):
        fallas.append("Revisá ej2_marcas: marcas [5,15,25,35,45].")
    for nombre, esperado, pista in [
        ("ej2_n", 30.0, "Σf=30"),
        ("ej2_suma_fm", 740.0, "Σfⱼmⱼ"),
        ("ej2_media_aprox", 740.0 / 30.0, "Σfⱼmⱼ/n"),
        ("ej2_frec_modal", 10.0, "frecuencia de la clase [20,30)"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _clase_modal_ok(ns.get("ej2_clase_modal")):
        fallas.append("Revisá ej2_clase_modal: la clase modal es 20-30.")
    if _como_bool(ns.get("ej2_es_aproximada")) is not True:
        fallas.append("Revisá ej2_es_aproximada: con marcas de clase la "
                      "media es aproximada; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: marcas, media desde "
                        "frecuencias y clase modal.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: medianas par/impar, modas y mediana desde tabla."""
    nombres = ["ej3_A_n", "ej3_A_mediana", "ej3_A_modas", "ej3_B_n",
               "ej3_B_mediana", "ej3_B_modas", "ej3_C_modas",
               "ej3_C_amodal", "ej3_D_n", "ej3_D_media",
               "ej3_D_mediana", "ej3_D_moda"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for nombre, esperado, pista in [
        ("ej3_A_n", 7.0, "n=7 para A"),
        ("ej3_A_mediana", 7.0, "mediana de A"),
        ("ej3_B_n", 6.0, "n=6 para B"),
        ("ej3_B_mediana", 4.0, "promedio de los dos centrales de B: (3+5)/2"),
        ("ej3_D_n", 8.0, "n=8 desde la tabla D"),
        ("ej3_D_media", 4.25, "Σfⱼxⱼ/n de D"),
        ("ej3_D_mediana", 5.0, "mediana de D desde la tabla"),
        ("ej3_D_moda", 5.0, "moda de D"),
    ]:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _modas_ok(ns.get("ej3_A_modas"), [7.0]):
        fallas.append("Revisá ej3_A_modas: la moda de A es 7.")
    if not _modas_ok(ns.get("ej3_B_modas"), [1.0, 5.0]):
        fallas.append("Revisá ej3_B_modas: B es bimodal, modas 1 y 5.")
    if not _modas_ok(ns.get("ej3_C_modas"), []):
        fallas.append("Revisá ej3_C_modas: C no tiene moda; respuesta [].")
    if _como_bool(ns.get("ej3_C_amodal")) is not True:
        fallas.append("Revisá ej3_C_amodal: todos los valores de C aparecen "
                      "una vez; es verdadero.")
    if not fallas:
        _reportar(True, "Lo automático está bien: medianas, modas, "
                        "multimodalidad y tabla.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4 (integrador): centro, forma y sensibilidad al extremo."""
    nombres = ["ej4_caso_n", "ej4_caso_suma", "ej4_caso_media",
               "ej4_caso_mediana", "ej4_caso_moda", "ej4_caso_suma_desv",
               "ej4_caso_suma_31", "ej4_caso_media_31",
               "ej4_caso_mediana_31", "ej4_caso_moda_31",
               "ej4_caso_cambio_media", "ej4_caso_cambio_mediana",
               "ej4_practica_n", "ej4_practica_suma", "ej4_practica_media",
               "ej4_practica_mediana", "ej4_practica_moda",
               "ej4_practica_suma_12", "ej4_practica_media_12",
               "ej4_practica_mediana_12", "ej4_practica_moda_12",
               "ej4_practica_cambio_media", "ej4_practica_cambio_mediana",
               "ej4_caso_forma", "ej4_unidad_caso", "ej4_unidad_practica",
               "ej4_letra_forma", "ej4_letra_eleccion",
               "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    numeric = [
        ("ej4_caso_n", 7.0, "n=7 facturas"),
        ("ej4_caso_suma", 230.0, "Σ costos=230"),
        ("ej4_caso_media", 230.0 / 7.0, "230/7"),
        ("ej4_caso_mediana", 25.0, "mediana del caso"),
        ("ej4_caso_moda", 22.0, "moda del caso"),
        ("ej4_caso_suma_desv", 0.0, "Σ(x−x̄)≈0"),
        ("ej4_caso_suma_31", 176.0, "Σ tras 85→31"),
        ("ej4_caso_media_31", 176.0 / 7.0, "media tras 85→31"),
        ("ej4_caso_mediana_31", 25.0, "mediana tras 85→31"),
        ("ej4_caso_moda_31", 22.0, "moda tras 85→31"),
        ("ej4_caso_cambio_media", 176.0 / 7.0 - 230.0 / 7.0,
         "media con 31 − media original"),
        ("ej4_caso_cambio_mediana", 0.0, "mediana con 31 − mediana original"),
        ("ej4_practica_n", 8.0, "n=8 sucursales"),
        ("ej4_practica_suma", 77.0, "Σ reclamos=77"),
        ("ej4_practica_media", 9.625, "77/8"),
        ("ej4_practica_mediana", 7.0, "mediana de práctica"),
        ("ej4_practica_moda", 5.0, "moda de práctica"),
        ("ej4_practica_suma_12", 59.0, "Σ tras 30→12"),
        ("ej4_practica_media_12", 7.375, "media tras 30→12"),
        ("ej4_practica_mediana_12", 7.0, "mediana tras 30→12"),
        ("ej4_practica_moda_12", 5.0, "moda tras 30→12"),
        ("ej4_practica_cambio_media", 7.375 - 9.625,
         "media con 12 − media original"),
        ("ej4_practica_cambio_mediana", 0.0,
         "mediana con 12 − mediana original"),
    ]
    for nombre, esperado, pista in numeric:
        if not _constante_ok(ns.get(nombre), esperado):
            fallas.append("Revisá " + nombre + ": es " + pista + ".")
    if not _forma_ok(ns.get("ej4_caso_forma")):
        fallas.append("Revisá ej4_caso_forma: el caso es asimétrico a la "
                      "derecha.")
    if not _unidad_montos_ok(ns.get("ej4_unidad_caso")):
        fallas.append("Revisá ej4_unidad_caso: miles de ARS.")
    if not _unidad_reclamos_ok(ns.get("ej4_unidad_practica")):
        fallas.append("Revisá ej4_unidad_practica: reclamos.")
    if not _letra_ok(ns.get("ej4_letra_forma"), "A"):
        fallas.append("Revisá ej4_letra_forma: el extremo plausible se "
                      "investiga y no se borra sin criterio.")
    if not _letra_ok(ns.get("ej4_letra_eleccion"), "A"):
        fallas.append("Revisá ej4_letra_eleccion: la elección depende del "
                      "tipo de variable y del contexto.")
    if not fallas:
        _reportar(True, "Lo automático está bien: caso, práctica, forma, "
                        "sensibilidad, unidades y lectura.", "")
    else:
        _reportar(False, "", _lista_fallas(fallas))
