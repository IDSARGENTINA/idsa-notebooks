"""Ayudas del notebook IDSA-07 U1.2 · Distribuciones y visualización estadística.

Validación formal: presencia, tipo, estructura, longitudes y coherencia
básica (por ejemplo, que los conteos sumen n). No contiene respuestas ni
valores esperados: la corrección de las respuestas vive en el validador
privado de build, fuera del repo público.

Además trae dos graficadores que dibujan, con las respuestas del alumno, la
versión honesta de las Figuras 8 y 9 y le ponen texto alternativo.
"""
from __future__ import annotations

import html as _html
import math
import os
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


def _texto_ok(valor, minimo=30, maximo=4000):
    return (isinstance(valor, str) and "___" not in valor
            and minimo <= len(valor.strip()) <= maximo)


def _como_bool(valor):
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor)
    if texto in ("true", "verdadero", "si", "1"):
        return True
    if texto in ("false", "falso", "no", "0"):
        return False
    return None


def _numero(valor):
    if isinstance(valor, bool) or _es_falta(valor):
        return None
    try:
        x = float(str(valor).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _entero_positivo(valor):
    x = _numero(valor)
    return x is not None and x.is_integer() and x > 0


def _vector_numerico(valor, largo, entero=False):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    if len(v) != largo:
        return False
    for x in v:
        z = _numero(x)
        if z is None or (entero and not z.is_integer()):
            return False
    return True


def _vector_en_rango(valor, largo, minimo, maximo, entero=False):
    if not _vector_numerico(valor, largo, entero=entero):
        return False
    return all(minimo <= float(x) <= maximo for x in valor)


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _unidad_formal(valor):
    if not isinstance(valor, str):
        return False
    t = valor.strip()
    return 2 <= len(t) <= 40 and "___" not in t


def _variable_formal(valor):
    """Acepta una de las dos variables del caso, con o sin guion bajo."""
    t = _texto(valor).replace("_", "").replace(" ", "")
    return t in ("visitasmes", "visitas", "esperamin", "espera")


def _lista_de_textos(valor, largo):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    if len(v) != largo:
        return False
    vistos = set()
    for x in v:
        t = _texto(x).strip()
        if not (2 <= len(t) <= 60) or t in vistos:
            return False
        vistos.add(t)
    return True


def _suma_numerica(valor):
    return sum(float(x) for x in valor)


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: formato de n, bins, conteos, centro y dispersión."""
    nombres = ["ej1_n", "ej1_inicio", "ej1_ancho", "ej1_conteos",
               "ej1_relativas", "ej1_media", "ej1_mediana", "ej1_s",
               "ej1_unidad", "ej1_letra_forma", "ej1_normal",
               "ej1_justificacion"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    if not _entero_positivo(ns.get("ej1_n")):
        fallas.append("Revisá ej1_n: usá un entero positivo.")
    ini = _numero(ns.get("ej1_inicio"))
    anc = _numero(ns.get("ej1_ancho"))
    if ini is None:
        fallas.append("Revisá ej1_inicio: usá un número.")
    elif ini < 0:
        fallas.append("Revisá ej1_inicio: no puede ser negativo.")
    if anc is None:
        fallas.append("Revisá ej1_ancho: usá un número.")
    elif anc <= 0:
        fallas.append("Revisá ej1_ancho: debe ser mayor que cero.")
    if not _vector_en_rango(ns.get("ej1_conteos"), 4, 0, 10**9, True):
        fallas.append("Revisá ej1_conteos: lista de cuatro enteros no "
                      "negativos.")
    if not _vector_en_rango(ns.get("ej1_relativas"), 4, 0, 1):
        fallas.append("Revisá ej1_relativas: lista de cuatro números "
                      "entre 0 y 1.")
    nval = _numero(ns.get("ej1_n"))
    if (nval is not None and _vector_numerico(ns.get("ej1_conteos"), 4, True)
            and _suma_numerica(ns.get("ej1_conteos")) != nval):
        fallas.append("Revisá ej1_conteos: los conteos deben sumar tu ej1_n.")
    if (_vector_en_rango(ns.get("ej1_relativas"), 4, 0, 1)
            and abs(_suma_numerica(ns.get("ej1_relativas")) - 1) > 0.02):
        fallas.append("Revisá ej1_relativas: las relativas deben sumar 1.")
    for k in ["ej1_media", "ej1_mediana"]:
        x = _numero(ns.get(k))
        if x is None or x <= 0:
            fallas.append("Revisá " + k + ": usá un número positivo.")
    xs = _numero(ns.get("ej1_s"))
    if xs is None or xs < 0:
        fallas.append("Revisá ej1_s: usá un número no negativo.")
    if not _unidad_formal(ns.get("ej1_unidad")):
        fallas.append("Revisá ej1_unidad: escribí una unidad, no ___.")
    if not _opcion_valida(ns.get("ej1_letra_forma")):
        fallas.append("Revisá ej1_letra_forma: elegí A, B, C o D.")
    if _como_bool(ns.get("ej1_normal")) is None:
        fallas.append("Revisá ej1_normal: respondé True o False.")
    if not _texto_ok(ns.get("ej1_justificacion"), 30):
        fallas.append("Revisá ej1_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: estructura de medias, medianas, cola, máximo y picos."""
    nombres = ["ej2_visitas_media", "ej2_visitas_mediana",
               "ej2_espera_media", "ej2_espera_mediana",
               "ej2_cola_derecha", "ej2_maximo", "ej2_sucursal_maximo",
               "ej2_horario_picos", "ej2_es_atipico",
               "ej2_letra_comparacion", "ej2_justificacion"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    for k in ["ej2_visitas_media", "ej2_visitas_mediana",
              "ej2_espera_media", "ej2_espera_mediana"]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": usá un número no negativo.")
    if not _variable_formal(ns.get("ej2_cola_derecha")):
        fallas.append("Revisá ej2_cola_derecha: escribí una de las dos "
                      "variables del caso.")
    xm = _numero(ns.get("ej2_maximo"))
    if xm is None or xm < 0:
        fallas.append("Revisá ej2_maximo: usá un número no negativo.")
    if not _unidad_formal(ns.get("ej2_sucursal_maximo")):
        fallas.append("Revisá ej2_sucursal_maximo: escribí una sucursal.")
    if not _vector_numerico(ns.get("ej2_horario_picos"), 2, entero=True):
        fallas.append("Revisá ej2_horario_picos: lista de dos horas enteras.")
    elif not all(0 <= float(x) <= 23 for x in ns.get("ej2_horario_picos")):
        fallas.append("Revisá ej2_horario_picos: cada hora debe estar "
                      "entre 0 y 23.")
    if _como_bool(ns.get("ej2_es_atipico")) is None:
        fallas.append("Revisá ej2_es_atipico: respondé True o False.")
    if not _opcion_valida(ns.get("ej2_letra_comparacion")):
        fallas.append("Revisá ej2_letra_comparacion: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej2_justificacion"), 30):
        fallas.append("Revisá ej2_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato de categorías, conteos, porcentajes y base."""
    nombres = ["ej3_orden", "ej3_conteos", "ej3_porcentajes", "ej3_n",
               "ej3_base", "ej3_unidad_eje", "ej3_letra_grafico",
               "ej3_justificacion"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    if not _lista_de_textos(ns.get("ej3_orden"), 3):
        fallas.append("Revisá ej3_orden: lista de tres categorías distintas, "
                      "sin repetir.")
    if not _vector_en_rango(ns.get("ej3_conteos"), 3, 0, 10**9, True):
        fallas.append("Revisá ej3_conteos: lista de tres enteros no "
                      "negativos.")
    if not _vector_en_rango(ns.get("ej3_porcentajes"), 3, 0, 100):
        fallas.append("Revisá ej3_porcentajes: lista de tres números "
                      "entre 0 y 100.")
    nval = _numero(ns.get("ej3_n"))
    if not _entero_positivo(ns.get("ej3_n")):
        fallas.append("Revisá ej3_n: usá un entero positivo.")
    if _numero(ns.get("ej3_base")) is None:
        fallas.append("Revisá ej3_base: usá un número.")
    if not _unidad_formal(ns.get("ej3_unidad_eje")):
        fallas.append("Revisá ej3_unidad_eje: escribí una unidad.")
    if not _opcion_valida(ns.get("ej3_letra_grafico")):
        fallas.append("Revisá ej3_letra_grafico: elegí A, B, C o D.")
    if not _texto_ok(ns.get("ej3_justificacion"), 30):
        fallas.append("Revisá ej3_justificacion: escribí una justificación "
                      "de al menos 30 caracteres.")
    if (nval is not None and _vector_numerico(ns.get("ej3_conteos"), 3, True)
            and _suma_numerica(ns.get("ej3_conteos")) != nval):
        fallas.append("Revisá ej3_conteos: los conteos deben sumar tu ej3_n.")
    if (_vector_en_rango(ns.get("ej3_porcentajes"), 3, 0, 100)
            and abs(_suma_numerica(ns.get("ej3_porcentajes")) - 100) > 0.1):
        fallas.append("Revisá ej3_porcentajes: los porcentajes deben "
                      "sumar 100.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de la elección, bins, centro y crítica."""
    nombres = ["ej4_grafico", "ej4_bin_inicio", "ej4_bin_ancho",
               "ej4_conteos", "ej4_n", "ej4_base", "ej4_problema",
               "ej4_media", "ej4_mediana", "ej4_letra_forma",
               "ej4_explicacion"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    for k in ["ej4_grafico", "ej4_problema", "ej4_letra_forma"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    if _numero(ns.get("ej4_bin_inicio")) is None:
        fallas.append("Revisá ej4_bin_inicio: usá un número.")
    anc = _numero(ns.get("ej4_bin_ancho"))
    if anc is None or anc <= 0:
        fallas.append("Revisá ej4_bin_ancho: usá un número mayor que cero.")
    if not _vector_en_rango(ns.get("ej4_conteos"), 5, 0, 10**9, True):
        fallas.append("Revisá ej4_conteos: lista de cinco enteros no "
                      "negativos.")
    nval = _numero(ns.get("ej4_n"))
    if not _entero_positivo(ns.get("ej4_n")):
        fallas.append("Revisá ej4_n: usá un entero positivo.")
    if _numero(ns.get("ej4_base")) is None:
        fallas.append("Revisá ej4_base: usá un número.")
    for k in ["ej4_media", "ej4_mediana"]:
        x = _numero(ns.get(k))
        if x is None or x < 0:
            fallas.append("Revisá " + k + ": usá un número no negativo.")
    if not _texto_ok(ns.get("ej4_explicacion"), 40):
        fallas.append("Revisá ej4_explicacion: escribí una explicación de "
                      "al menos 40 caracteres.")
    if (nval is not None and _vector_numerico(ns.get("ej4_conteos"), 5, True)
            and _suma_numerica(ns.get("ej4_conteos")) != nval):
        fallas.append("Revisá ej4_conteos: los conteos deben sumar tu ej4_n.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


# ---------------------------------------------------------------------------
# Graficadores de las respuestas. Devuelven HTML con texto alternativo para
# que la figura construida por el alumno también sea accesible.
# ---------------------------------------------------------------------------

def con_coma(valor, decimales=2):
    """Formatea un número con coma decimal y punto de miles."""
    s = f"{valor:,.{decimales}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _mostrar_png(fig, alt, ancho=760):
    import base64
    import io
    from IPython.display import HTML, display

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130,
                facecolor="white")
    datos = base64.b64encode(buf.getvalue()).decode("ascii")
    display(HTML(
        f'<img alt="{_html.escape(alt, quote=True)}" '
        f'src="data:image/png;base64,{datos}" width="{ancho}">'
    ))


def dibujar_barras_tipo(orden, conteos, porcentajes, n):
    """Figura 8: barras de tipo armadas con las respuestas del Ejercicio 3."""
    if _es_falta(orden) or _es_falta(conteos) or _es_falta(porcentajes) \
            or _es_falta(n):
        print("Completá el Ejercicio 3 y volvé a ejecutar esta celda.")
        return
    try:
        etiquetas = [str(x) for x in orden]
        alturas = [float(x) for x in conteos]
        pcts = [float(x) for x in porcentajes]
        n_val = int(float(n))
    except (TypeError, ValueError):
        print("Revisá que el orden tenga tres categorías y los conteos, "
              "tres números.")
        return
    if not (len(etiquetas) == len(alturas) == len(pcts) == 3):
        print("Revisá que el orden, los conteos y los porcentajes "
              "tengan tres elementos.")
        return

    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(7.2, 4.0), dpi=130)
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111)
    ax.bar(range(3), alturas, width=0.62, color="#5b8db8",
           edgecolor="#1f4e79", linewidth=1.2)
    ax.set_xticks(range(3), etiquetas)
    ax.set_ylim(0, max(alturas) * 1.28)
    ax.set_xlabel("Tipo de sucursal (categoría nominal)")
    ax.set_ylabel("Sucursales (conteo)")
    ax.set_title(f"Tipo de sucursal en la RBPC: conteo y porcentaje "
                 f"(n = {n_val})")
    for i, (c, p) in enumerate(zip(alturas, pcts)):
        ax.text(i, c + 0.08, f"{c:.0f}  ({p:.0f}\u00a0%)", ha="center",
                va="bottom", fontsize=10.5)
    ax.grid(axis="y", color="#d1d5db", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.text(0.01, -0.06,
             "Fuente: rbpc_sucursales.csv (sintético). Base 0. "
             "Cada barra es una categoría; n = " + str(n_val) + ".",
             fontsize=8.3, color="#4b5563")
    fig.tight_layout()
    alt = ("Gráfico de barras de tipo de sucursal (n = " + str(n_val) +
           "). " + "; ".join(
               f"{e}: {c:.0f} ({p:.0f}\u00a0%)"
               for e, c, p in zip(etiquetas, alturas, pcts)) +
           ". Eje vertical: sucursales (conteo), empieza en 0. "
           "Cada barra muestra su conteo y su porcentaje.")
    _mostrar_png(fig, alt)


def dibujar_histograma_practica(valores, inicio, ancho):
    """Figura 9: histograma de práctica con los bins respondidos en Ej4."""
    if _es_falta(inicio) or _es_falta(ancho):
        print("Completá el Ejercicio 4 y volvé a ejecutar esta celda.")
        return
    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    try:
        ini = float(inicio)
        anc = float(ancho)
        v = np.asarray(valores, dtype=float)
    except (TypeError, ValueError):
        print("Revisá ej4_bin_inicio y ej4_bin_ancho: deben ser números.")
        return
    if anc <= 0 or ini > v.min():
        print("Revisá los bins: el ancho debe ser positivo y el inicio "
              "no puede quedar por encima del mínimo.")
        return
    n_bins = int(np.ceil((v.max() - ini) / anc))
    if n_bins > 30:
        print("Con ese ancho saldrían demasiados bins; probá uno mayor.")
        return
    bordes = ini + np.arange(n_bins + 1) * anc
    cuentas, _ = np.histogram(v, bins=bordes)
    n_val = len(v)

    fig = Figure(figsize=(7.2, 4.0), dpi=130)
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111)
    ax.bar(bordes[:-1], cuentas, width=anc, align="edge", color="#5b8db8",
           edgecolor="#1f4e79", linewidth=1.1)
    for x, c in zip(bordes[:-1], cuentas):
        ax.text(x + anc / 2, c + 0.08, f"{c:.0f}", ha="center",
                va="bottom", fontsize=10.5)
    ax.set_ylim(0, max(cuentas.max() * 1.25, 1))
    ax.set_xlim(bordes[0], bordes[-1])
    ax.set_xticks(bordes)
    ax.set_xlabel("visitas_diarias (visitas/día)")
    ax.set_ylabel("Días (conteo)")
    ax.set_title("Práctica: visitas diarias, bins de "
                 f"{anc:g} desde {ini:g} (n = {n_val})")
    ax.grid(axis="y", color="#d1d5db", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.text(0.01, -0.06,
             "Fuente: practica_visualizacion.csv (sintético), catorce días. "
             "Intervalos [a, b); el último incluye el extremo superior.",
             fontsize=8.3, color="#4b5563")
    fig.tight_layout()
    tramos = "; ".join(
        f"[{bordes[i]:g}, {bordes[i + 1]:g}): {int(cuentas[i])}"
        for i in range(n_bins))
    alt = (f"Histograma de visitas_diarias de la práctica (n = {n_val}) con "
           f"bins de ancho {anc:g} desde {ini:g}. {tramos}. "
           "Eje vertical: días (conteo), empieza en 0.")
    _mostrar_png(fig, alt)
