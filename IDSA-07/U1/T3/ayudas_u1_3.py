"""Ayudas del notebook IDSA-07 U1.3 · Valores atípicos.

Validación formal: presencia, tipo, estructura, longitudes, rangos y
coherencia básica. No contiene respuestas ni valores esperados: la corrección
vive en el validador privado de build, fuera del repo público.
También dibuja, con las respuestas del alumno, el boxplot de práctica.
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


def _texto_ok(valor, minimo=20):
    return (isinstance(valor, str) and "___" not in valor
            and len(valor.strip()) >= minimo)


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


def _vector_numerico(valor, largo):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    if len(v) != largo:
        return False
    return all(_numero(x) is not None for x in v)


def _lista_numerica(valor):
    if isinstance(valor, (str, bytes)) or _es_falta(valor):
        return False
    try:
        v = list(valor)
    except TypeError:
        return False
    return all(_numero(x) is not None for x in v)


def _opcion_valida(valor):
    t = _texto(valor).strip().strip(". ").replace(" ", "")
    return t in ("a", "b", "c", "d", "opciona", "opcionb",
                 "opcionc", "opciond")


def _lista_fallas(fallas):
    return "Hay cosas para revisar:\n- " + "\n- ".join(fallas)


def _revision_formal(bien):
    return ("Lo automático revisó presencia, formato y estructura. "
            "Revisión cualitativa: compará con los criterios de la solución. "
            + bien)


def verificar_ej1(ns):
    """Ejercicio 1: formato/coherencia de orden, cuartiles e IQR."""
    nombres = ["ej1_n", "ej1_n_mitad", "ej1_orden", "ej1_q1", "ej1_q2",
        "ej1_q3", "ej1_iqr", "ej1_unidad_iqr", "ej1_metodo",
        "ej1_letra_cuartiles"]
    if not _pedir_celda(ns, nombres, "1"):
        return
    fallas = []
    n = _numero(ns.get("ej1_n"))
    if n is None or not n.is_integer() or n <= 0:
        fallas.append("Revisá ej1_n: usá un entero positivo.")
        n = None
    if n is not None and not _vector_numerico(ns.get("ej1_orden"), int(n)):
        fallas.append("Revisá ej1_orden: lista de n números.")
    if n is not None and _vector_numerico(ns.get("ej1_orden"), int(n)):
        v = [float(x) for x in ns.get("ej1_orden")]
        if v != sorted(v):
            fallas.append("Revisá ej1_orden: debe estar en orden ascendente.")
    m = _numero(ns.get("ej1_n_mitad"))
    if m is None or not m.is_integer() or m <= 0:
        fallas.append("Revisá ej1_n_mitad: usá un entero positivo.")
    elif n is not None and 2 * m != n:
        fallas.append("Revisá ej1_n_mitad: debe corresponder a la mitad de n.")
    q = [_numero(ns.get(k)) for k in ("ej1_q1", "ej1_q2", "ej1_q3")]
    if any(x is None for x in q):
        fallas.append("Revisá ej1_q1, ej1_q2 y ej1_q3: usá números.")
    elif not (q[0] <= q[1] <= q[2]):
        fallas.append("Revisá los cuartiles: Q1 ≤ Q2 ≤ Q3.")
    iqr = _numero(ns.get("ej1_iqr"))
    if iqr is None:
        fallas.append("Revisá ej1_iqr: usá un número.")
    elif not any(x is None for x in q) and not math.isclose(
            iqr, q[2] - q[0], rel_tol=1e-9, abs_tol=1e-3):
        fallas.append("Revisá ej1_iqr: debe ser Q3−Q1 con tus cuartiles.")
    if not _texto_ok(ns.get("ej1_unidad_iqr"), 2):
        fallas.append("Revisá ej1_unidad_iqr: escribí una unidad.")
    if not _texto_ok(ns.get("ej1_metodo"), 2):
        fallas.append("Revisá ej1_metodo: declarar el método.")
    if not _opcion_valida(ns.get("ej1_letra_cuartiles")):
        fallas.append("Revisá ej1_letra_cuartiles: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 1."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej2(ns):
    """Ejercicio 2: formato de cercas, candidatos y bigotes."""
    nombres = ["ej2_cerca_inf", "ej2_cerca_sup", "ej2_candidatos_bajos",
        "ej2_candidatos_altos", "ej2_bigote_inf", "ej2_bigote_sup",
        "ej2_candidato_turno", "ej2_unidad_cercas", "ej2_letra_boxplot"]
    if not _pedir_celda(ns, nombres, "2"):
        return
    fallas = []
    ci = _numero(ns.get("ej2_cerca_inf"))
    cs = _numero(ns.get("ej2_cerca_sup"))
    if ci is None or cs is None:
        fallas.append("Revisá las cercas: usá números.")
    elif ci > cs:
        fallas.append("Revisá las cercas: la inferior no puede superar la "
                      "superior.")
    for k in ["ej2_candidatos_bajos", "ej2_candidatos_altos"]:
        if not _lista_numerica(ns.get(k)):
            fallas.append("Revisá " + k + ": usá una lista de números "
                          "(puede estar vacía).")
    bi = _numero(ns.get("ej2_bigote_inf"))
    bs = _numero(ns.get("ej2_bigote_sup"))
    if bi is None or bs is None:
        fallas.append("Revisá los bigotes: usá números.")
    elif bi > bs:
        fallas.append("Revisá los bigotes: el inferior no puede superar el "
                      "superior.")
    if not _texto_ok(ns.get("ej2_candidato_turno"), 2):
        fallas.append("Revisá ej2_candidato_turno: escribí el turno.")
    if not _texto_ok(ns.get("ej2_unidad_cercas"), 2):
        fallas.append("Revisá ej2_unidad_cercas: escribí la unidad.")
    if not _opcion_valida(ns.get("ej2_letra_boxplot")):
        fallas.append("Revisá ej2_letra_boxplot: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 2."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej3(ns):
    """Ejercicio 3: formato y coherencia de la comparación con/sin 37."""
    nombres = ["ej3_n", "ej3_media", "ej3_mediana", "ej3_s", "ej3_rango",
        "ej3_iqr", "ej3_denominador_s", "ej3_sin37_n", "ej3_sin37_media",
        "ej3_sin37_mediana", "ej3_sin37_s", "ej3_sin37_rango",
        "ej3_sin37_q1", "ej3_sin37_q3", "ej3_sin37_iqr",
        "ej3_sin37_denominador_s", "ej3_letra_robustez"]
    if not _pedir_celda(ns, nombres, "3"):
        return
    fallas = []
    for k in ["ej3_n", "ej3_denominador_s", "ej3_sin37_n",
              "ej3_sin37_denominador_s"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    for k in ["ej3_media", "ej3_mediana", "ej3_s", "ej3_rango", "ej3_iqr",
        "ej3_sin37_media", "ej3_sin37_mediana", "ej3_sin37_s",
        "ej3_sin37_rango", "ej3_sin37_q1", "ej3_sin37_q3", "ej3_sin37_iqr"]:
        if _numero(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": usá un número.")
    for k in ["ej3_s", "ej3_rango", "ej3_iqr", "ej3_sin37_s",
              "ej3_sin37_rango", "ej3_sin37_iqr"]:
        x = _numero(ns.get(k))
        if x is not None and x < 0:
            fallas.append("Revisá " + k + ": no puede ser negativo.")
    n = _numero(ns.get("ej3_n")); d = _numero(ns.get("ej3_denominador_s"))
    if n is not None and d is not None and d != n - 1:
        fallas.append("Revisá ej3_denominador_s: para s es n−1.")
    sn = _numero(ns.get("ej3_sin37_n"))
    sd = _numero(ns.get("ej3_sin37_denominador_s"))
    if sn is not None and sd is not None and sd != sn - 1:
        fallas.append("Revisá ej3_sin37_denominador_s: para s es n−1.")
    if n is not None and sn is not None and sn != n - 1:
        fallas.append("Revisá ej3_sin37_n: al quitar un dato queda n−1.")
    if not _opcion_valida(ns.get("ej3_letra_robustez")):
        fallas.append("Revisá ej3_letra_robustez: elegí A, B, C o D.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 3."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


def verificar_ej4(ns):
    """Ejercicio 4: formato de la evaluación, decisión y reporte."""
    nombres = ["ej4_candidato_turno", "ej4_candidato_valor",
        "ej4_error_confirmado", "ej4_borrar_automatico",
        "ej4_investigar_antes", "ej4_verificar_fuente_unidad",
        "ej4_revisar_contexto", "ej4_conservar_si_real",
        "ej4_corregir_si_error", "ej4_reportar_ambas_versiones",
        "ej4_letra_investigacion", "ej4_letra_reporte", "ej4_n_original",
        "ej4_n_sensibilidad", "ej4_explicacion_final"]
    if not _pedir_celda(ns, nombres, "4"):
        return
    fallas = []
    if not _texto_ok(ns.get("ej4_candidato_turno"), 2):
        fallas.append("Revisá ej4_candidato_turno: escribí el turno.")
    if _numero(ns.get("ej4_candidato_valor")) is None:
        fallas.append("Revisá ej4_candidato_valor: usá un número.")
    for k in ["ej4_error_confirmado", "ej4_borrar_automatico",
        "ej4_investigar_antes", "ej4_verificar_fuente_unidad",
        "ej4_revisar_contexto", "ej4_conservar_si_real",
        "ej4_corregir_si_error", "ej4_reportar_ambas_versiones"]:
        if _como_bool(ns.get(k)) is None:
            fallas.append("Revisá " + k + ": respondé True o False.")
    for k in ["ej4_letra_investigacion", "ej4_letra_reporte"]:
        if not _opcion_valida(ns.get(k)):
            fallas.append("Revisá " + k + ": elegí A, B, C o D.")
    for k in ["ej4_n_original", "ej4_n_sensibilidad"]:
        if not _entero_positivo(ns.get(k)):
            fallas.append("Revisá " + k + ": usá un entero positivo.")
    no = _numero(ns.get("ej4_n_original"))
    nsens = _numero(ns.get("ej4_n_sensibilidad"))
    if no is not None and nsens is not None and no != nsens + 1:
        fallas.append("Revisá ej4_n_original y ej4_n_sensibilidad: la "
                      "sensibilidad quita un dato.")
    if not _texto_ok(ns.get("ej4_explicacion_final"), 80):
        fallas.append("Revisá ej4_explicacion_final: escribí una explicación "
                      "de al menos 80 caracteres.")
    if not fallas:
        _reportar(True, _revision_formal("Ejercicio 4."), "")
    else:
        _reportar(False, "", _lista_fallas(fallas))


# ---------------------------------------------------------------------------
# Boxplot de práctica construido con las respuestas del alumno.
# ---------------------------------------------------------------------------

def _num_txt(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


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


def dibujar_boxplot_practica(ns):
    """Dibuja el boxplot de práctica con los cuartiles y bigotes del alumno."""
    campos = ["ej1_n", "ej1_q1", "ej1_q2", "ej1_q3", "ej2_cerca_inf",
              "ej2_cerca_sup", "ej2_bigote_inf", "ej2_bigote_sup",
              "ej2_candidatos_bajos", "ej2_candidatos_altos"]
    if any(_es_falta(ns.get(c)) for c in campos):
        print("Completá los Ejercicios 1 y 2 y volvé a ejecutar esta celda.")
        return
    try:
        n = int(float(ns["ej1_n"]))
        q1 = float(ns["ej1_q1"])
        q2 = float(ns["ej1_q2"])
        q3 = float(ns["ej1_q3"])
        ci = float(ns["ej2_cerca_inf"])
        cs = float(ns["ej2_cerca_sup"])
        bi = float(ns["ej2_bigote_inf"])
        bs = float(ns["ej2_bigote_sup"])
        bajos = [float(x) for x in ns["ej2_candidatos_bajos"]]
        altos = [float(x) for x in ns["ej2_candidatos_altos"]]
    except (TypeError, ValueError):
        print("Revisá los valores numéricos de los Ejercicios 1 y 2.")
        return

    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle

    fig = Figure(figsize=(8.6, 3.8), dpi=130)
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111)
    ax.add_patch(Rectangle((q1, -0.22), q3 - q1, 0.44,
                           facecolor="#DBEAFE", edgecolor="#1E3A8A",
                           linewidth=1.8))
    ax.plot([q2, q2], [-0.22, 0.22], color="#1E3A8A", lw=2.4)
    ax.plot([bi, q1], [0, 0], color="#111827", lw=1.8)
    ax.plot([q3, bs], [0, 0], color="#111827", lw=1.8)
    ax.plot([bi, bi], [-0.1, 0.1], color="#111827", lw=1.8)
    ax.plot([bs, bs], [-0.1, 0.1], color="#111827", lw=1.8)
    candidatos = bajos + altos
    if candidatos:
        ax.scatter(candidatos, [0] * len(candidatos), s=55,
                   color="#9A3412", zorder=4)
    vals = [q1, q3, bi, bs] + candidatos
    xmin, xmax = min(vals) - 1, max(vals) + 1
    if xmin <= ci <= xmax:
        ax.axvline(ci, color="#9A3412", ls=":", lw=1.2)
    if xmin <= cs <= xmax:
        ax.axvline(cs, color="#9A3412", ls=":", lw=1.2)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(-0.7, 0.8)
    ax.set_yticks([])
    ax.set_xlabel("Espera por turno (min)")
    ax.set_title(f"Práctica: boxplot de espera (n = {n}, método Tukey)")
    ax.grid(axis="x", color="#D1D5DB", lw=0.5)
    ax.set_axisbelow(True)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    if ci < xmin:
        estado_ci = ("cerca inferior = " + _num_txt(ci)
                     + " min, fuera del eje: no se dibuja")
    else:
        estado_ci = ("cerca inferior = " + _num_txt(ci)
                     + " min, línea punteada")
    if cs > xmax:
        estado_cs = ("cerca superior = " + _num_txt(cs)
                     + " min, fuera del eje: no se dibuja")
    else:
        estado_cs = ("cerca superior = " + _num_txt(cs)
                     + " min, línea punteada")
    alt = ("Boxplot de práctica (n=" + str(n) + ", método Tukey). "
           + "La caja va de Q1 = " + _num_txt(q1) + " a Q3 = "
           + _num_txt(q3) + " min; la mediana es " + _num_txt(q2)
           + " min. Los bigotes llegan a " + _num_txt(bi) + " y "
           + _num_txt(bs) + " min. "
           + ("Candidatos altos: " + ", ".join(_num_txt(x) for x in altos)
              if altos else "Sin candidatos altos")
           + "; candidatos bajos: "
           + (", ".join(_num_txt(x) for x in bajos) if bajos else "ninguno")
           + ". Cercas de Tukey: " + estado_ci + "; " + estado_cs + ".")
    _mostrar_png(fig, alt, ancho=760)
