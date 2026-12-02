"""Dashboard interactivo: renuncia de empleados (dataset IBM HR Attrition).

Tarea 4 - Programación para el análisis de datos (UNAD).
Extiende el EDA de la Tarea 3: mismos datos, mismas conclusiones, presentadas
de forma interactiva para una audiencia no técnica.
Ejecución local: streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.figure import Figure
from scipy import stats

st.set_page_config(page_title="¿Por qué renuncian los empleados?", layout="wide")

ARCHIVO = Path(__file__).parent / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
COLORES = {"No": "#4C78A8", "Sí": "#E4572E"}  # azul = se queda, naranja = renuncia
sns.set_theme(style="whitegrid")


# ---------------------------------------------------------------- Utilidades
def miles(x):
    """Formato con punto de miles (4.787), como se usa en español."""
    return f"{x:,.0f}".replace(",", ".")


def pct(x, dec=1):
    """Porcentaje con coma decimal (16,1 %)."""
    return f"{x:.{dec}f} %".replace(".", ",")


def dec(x, n=1):
    """Número con coma decimal."""
    return f"{x:.{n}f}".replace(".", ",")


def nueva_fig(ancho=7, alto=4.5):
    """Figura sin pyplot: no acumula memoria entre ejecuciones de la app."""
    fig = Figure(figsize=(ancho, alto), layout="constrained")
    return fig, fig.subplots()


# ---------------------------------------------------------------- Datos
@st.cache_data
def cargar_datos():
    df = pd.read_csv(ARCHIVO)
    df["Renuncia"] = df["Attrition"].map({"Yes": "Sí", "No": "No"})
    df["HorasExtra"] = df["OverTime"].map({"Yes": "Sí", "No": "No"})
    # Rangos de ingreso por cuartiles de TODO el dataset (igual que en la Tarea 3)
    q1, q3 = df["MonthlyIncome"].quantile([0.25, 0.75])
    df["RangoIngreso"] = pd.cut(df["MonthlyIncome"], [0, q1, q3, np.inf],
                                labels=["Bajo", "Medio", "Alto"])
    return df, q1, q3


@st.cache_data
def pruebas_estadisticas(_df):
    """Pruebas de la Tarea 3 (Parte 1.7) sobre el dataset completo.
    El guion bajo en _df evita que Streamlit calcule un hash de la tabla en cada ejecución."""
    si = _df.loc[_df["Renuncia"] == "Sí", "MonthlyIncome"]
    no = _df.loc[_df["Renuncia"] == "No", "MonthlyIncome"]
    t, p_t = stats.ttest_ind(si, no)                      # Student, como en la Tarea 3
    p_welch = stats.ttest_ind(si, no, equal_var=False).pvalue
    p_u = stats.mannwhitneyu(si, no).pvalue
    sp = np.sqrt(((len(si) - 1) * si.var() + (len(no) - 1) * no.var()) / (len(si) + len(no) - 2))
    tabla = pd.crosstab(_df["HorasExtra"], _df["Renuncia"])
    chi2, p_chi, gl, _ = stats.chi2_contingency(tabla)
    tasas = tabla["Sí"] / tabla.sum(axis=1) * 100
    return {"media_si": si.mean(), "media_no": no.mean(), "t": t, "p_t": p_t,
            "p_welch": p_welch, "p_u": p_u, "d": (si.mean() - no.mean()) / sp,
            "chi2": chi2, "p_chi": p_chi, "gl": gl,
            "v": np.sqrt(chi2 / (len(_df) * (min(tabla.shape) - 1))),
            "tasa_si": tasas["Sí"], "tasa_no": tasas["No"]}


if not ARCHIVO.exists():
    st.error(f"No se encontró el archivo de datos {ARCHIVO.name} junto a app.py.")
    st.stop()

df, q1, q3 = cargar_datos()
res = pruebas_estadisticas(df)
total = len(df)
tasa_total = (df["Renuncia"] == "Sí").mean() * 100
razon = res["tasa_si"] / res["tasa_no"]
ING_MIN, ING_MAX = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
EDAD_MIN, EDAD_MAX = int(df["Age"].min()), int(df["Age"].max())


def restablecer_filtros():
    st.session_state.depto = "Todos"
    st.session_state.horas = "Todas"
    st.session_state.ingreso = (ING_MIN, ING_MAX)
    st.session_state.edad = (EDAD_MIN, EDAD_MAX)


# ---------------------------------------------------------------- Encabezado y resumen
st.title("¿Por qué renuncian los empleados? Un análisis del dataset IBM HR Attrition")
st.markdown(
    f"Tablero interactivo con el análisis de **{miles(total)} empleados** de una empresa "
    "(datos de ejemplo de IBM publicados en Kaggle). Los filtros de la barra lateral actualizan "
    "las secciones *Exploración de datos* y *Visualizaciones*; *Validación estadística* y "
    "*Hallazgos* resumen el análisis completo.")

r1, r2, r3 = st.columns(3)
r1.metric("Empleados que renunciaron", pct(tasa_total), border=True)
r2.metric("Renuncia con horas extra", pct(res["tasa_si"]),
          delta=f"{dec(razon)} veces la de quienes no las hacen",
          delta_color="off", border=True)
r3.metric("Sueldo de quienes renuncian", miles(res["media_si"]),
          delta=f"{miles(res['media_si'] - res['media_no'])} frente a quienes se quedan",
          delta_color="off", border=True)

# ---------------------------------------------------------------- Sidebar (filtros)
with st.sidebar:
    st.header("Filtros")
    depto = st.selectbox("Departamento", ["Todos"] + sorted(df["Department"].unique()), key="depto")
    horas = st.selectbox("¿Hace horas extra?", ["Todas", "Sí", "No"], key="horas")
    rango_ing = st.slider("Ingreso mensual (USD, datos de ejemplo)", ING_MIN, ING_MAX,
                          (ING_MIN, ING_MAX), step=100, key="ingreso")
    rango_edad = st.slider("Edad (años)", EDAD_MIN, EDAD_MAX, (EDAD_MIN, EDAD_MAX), key="edad")
    st.button("Restablecer filtros", on_click=restablecer_filtros)

filtrado = df[df["MonthlyIncome"].between(*rango_ing) & df["Age"].between(*rango_edad)]
if depto != "Todos":
    filtrado = filtrado[filtrado["Department"] == depto]
if horas != "Todas":
    filtrado = filtrado[filtrado["HorasExtra"] == horas]

with st.sidebar:
    st.markdown(f"**Mostrando {miles(len(filtrado))} de {miles(total)} empleados**")
    st.caption("Los rangos de ingreso Bajo / Medio / Alto de los gráficos no cambian con el filtro: "
               f"Bajo hasta {miles(q1)}, Medio hasta {miles(q3)} y Alto por encima.")

if filtrado.empty:
    st.warning("Con esos filtros no queda ningún empleado. Amplíe los rangos o use «Restablecer filtros».")
    st.stop()

# ---------------------------------------------------------------- 1. Exploración
st.header("1. Exploración de datos")
ingreso = filtrado["MonthlyIncome"]
desv = ingreso.std() if len(ingreso) > 1 else np.nan
cv = desv / ingreso.mean() * 100
tasa_filtro = (filtrado["Renuncia"] == "Sí").mean() * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Empleados (registros)", miles(len(filtrado)), border=True)
c2.metric("Ingreso mensual medio", miles(ingreso.mean()), border=True)
c3.metric("Desv. estándar del ingreso", "—" if np.isnan(desv) else miles(desv), border=True)
c4.metric("Coeficiente de variación", "—" if np.isnan(cv) else pct(cv, 0), border=True)
c5.metric("Renuncia", pct(tasa_filtro), delta=f"{dec(tasa_filtro - tasa_total)} pts. vs. el total",
          delta_color="off", border=True)

if not np.isnan(cv):
    nivel = ("baja: los ingresos son parecidos entre sí" if cv < 15 else
             "moderada: hay diferencias visibles entre ingresos" if cv < 30 else
             "alta: los ingresos son muy distintos entre empleados")
    st.info(f"**Cómo leer estas cifras.** El ingreso medio es {miles(ingreso.mean())} y la desviación "
            f"estándar es {miles(desv)}: el ingreso típico se aleja unos {miles(desv)} del promedio. "
            f"Eso equivale a un coeficiente de variación de {pct(cv, 0)}, una dispersión **{nivel}** "
            "(referencia: menos de 15 % baja, de 15 % a 30 % moderada, más de 30 % alta).")

st.dataframe(
    filtrado[["EmployeeNumber", "Age", "Department", "JobRole", "JobLevel", "MonthlyIncome",
              "YearsAtCompany", "HorasExtra", "Renuncia"]],
    hide_index=True,
    column_config={"EmployeeNumber": "N.º empleado", "Age": "Edad", "Department": "Departamento",
                   "JobRole": "Cargo", "JobLevel": "Nivel del cargo",
                   "MonthlyIncome": st.column_config.NumberColumn("Ingreso mensual", format="%d"),
                   "YearsAtCompany": "Años en la empresa", "HorasExtra": "Horas extra",
                   "Renuncia": "¿Renunció?"})
st.caption(f"Tabla con {miles(len(filtrado))} empleados según los filtros activos "
           "(se puede ordenar haciendo clic en el nombre de cada columna).")

# ---------------------------------------------------------------- 2. Visualizaciones
st.header("2. Visualizaciones")
col_a, col_b = st.columns(2)

# Gráfico 1: barras de cargos
with col_a:
    st.subheader("Empleados por cargo")
    fig, ax = nueva_fig()
    orden = filtrado["JobRole"].value_counts().index
    sns.countplot(data=filtrado, y="JobRole", order=orden, color="#4C78A8", ax=ax)
    for cont in ax.containers:
        ax.bar_label(cont, padding=3, fontsize=9)
    ax.set_title("Cantidad de empleados en cada cargo")
    ax.set_xlabel("Número de empleados")
    ax.set_ylabel("Cargo")
    ax.margins(x=0.12)
    st.pyplot(fig)
    st.markdown("**Cómo leerlo:** cada barra es un cargo; cuanto más larga, más personas lo ocupan. "
                "Muestra dónde se concentra la plantilla bajo los filtros elegidos.")

# Gráfico 2: boxplot de ingreso según renuncia
with col_b:
    st.subheader("Ingreso mensual según renuncia")
    fig, ax = nueva_fig()
    sns.boxplot(data=filtrado, x="Renuncia", y="MonthlyIncome", order=["No", "Sí"],
                hue="Renuncia", palette=COLORES, legend=False, ax=ax)
    ax.set_title("Ingreso de quienes se quedan y de quienes renuncian")
    ax.set_xlabel("¿Renunció? (No = se queda, Sí = renuncia)")
    ax.set_ylabel("Ingreso mensual (USD, datos de ejemplo)")
    st.pyplot(fig)
    st.markdown("**Cómo leerlo:** la línea del centro de cada caja es el ingreso del empleado "
                "'del medio' del grupo; la caja reúne a la mitad de las personas y los puntos "
                "sueltos son ingresos excepcionalmente altos (casi todos, directivos).")

col_c, col_d = st.columns(2)

# Gráfico 3: violín de antigüedad por rango de ingreso
with col_c:
    st.subheader("Antigüedad por rango de ingreso")
    fig, ax = nueva_fig()
    niveles = [n for n in ["No", "Sí"] if n in filtrado["Renuncia"].unique()]
    sns.violinplot(data=filtrado, x="RangoIngreso", y="YearsAtCompany", hue="Renuncia",
                   order=["Bajo", "Medio", "Alto"], hue_order=niveles,
                   split=len(niveles) == 2, inner="quartile", cut=0,
                   palette=COLORES, linewidth=1, ax=ax)
    ax.set_title("Años en la empresa según rango de ingreso y renuncia")
    ax.set_xlabel("Rango de ingreso mensual")
    ax.set_ylabel("Años en la empresa")
    ax.legend(title="¿Renunció?", loc="upper right")
    st.pyplot(fig)
    st.markdown("**Cómo leerlo:** el ancho de cada 'violín' indica cuántas personas hay con esa "
                "antigüedad; la mitad izquierda (azul) son quienes se quedan y la derecha "
                "(naranja) quienes renuncian. Las renuncias se concentran en pocos años de antigüedad.")
    pocos = filtrado.groupby(["RangoIngreso", "Renuncia"], observed=True).size()
    if (pocos < 30).any() or len(pocos) < 6:
        st.caption("⚠️ Con estos filtros algún grupo tiene menos de 30 empleados: la forma del "
                   "gráfico puede engañar, úsela solo como orientación.")

# Gráfico 4: pie de renuncia
with col_d:
    st.subheader("Proporción de renuncia")
    fig, ax = nueva_fig()
    conteo = filtrado["Renuncia"].value_counts().reindex(["No", "Sí"]).fillna(0)
    ax.pie(conteo, labels=["Se quedan", "Renuncian"], colors=[COLORES["No"], COLORES["Sí"]],
           autopct="%1.1f%%", startangle=90, wedgeprops={"edgecolor": "white"})
    ax.set_title("De cada 100 empleados, ¿cuántos renuncian?")
    ax.legend(title="Situación", loc="lower right", labels=["Se quedan", "Renuncian"])
    st.pyplot(fig)
    st.markdown("**Cómo leerlo:** muestra la parte del total que renuncia. "
                "**Limitaciones del gráfico de torta:** sirve para una sola proporción con dos "
                "categorías, pero no permite comparar grupos entre sí ni ver tamaños absolutos "
                "(con pocos empleados filtrados, un cambio de una sola persona mueve mucho la porción).")

# ---------------------------------------------------------------- 3. Validación estadística
st.header("3. Validación estadística")
st.caption(f"Estas pruebas se calcularon con los {miles(total)} empleados (no cambian con los "
           "filtros), tal como en el análisis de la Tarea 3.")

v1, v2 = st.columns(2)
with v1:
    st.subheader("¿Quienes renuncian ganan menos?")
    st.markdown(
        f"Quienes renunciaron ganaban en promedio **{miles(res['media_si'])}** al mes y quienes se "
        f"quedaron, **{miles(res['media_no'])}**. La prueba confirma que esa diferencia es "
        "**demasiado grande para ser casualidad**: si en realidad no hubiera relación entre el "
        "ingreso y la renuncia, ver una diferencia así sería extremadamente raro. "
        "Es una diferencia de tamaño moderado, no de unos pocos dólares.")
    with st.expander("Ver detalle técnico (prueba t de Student)"):
        st.write(f"t = {res['t']:.2f}; valor p = {res['p_t']:.1e}; d de Cohen = {res['d']:.2f}. "
                 f"Con la variante de Welch (no supone varianzas iguales) el valor p es {res['p_welch']:.1e} "
                 f"y con Mann-Whitney (no supone distribución normal), {res['p_u']:.1e}: "
                 "la conclusión no cambia.")
with v2:
    st.subheader("¿Las horas extra se asocian con renunciar?")
    st.markdown(
        f"Entre quienes hacen horas extra renunció el **{pct(res['tasa_si'])}**; entre quienes no "
        f"las hacen, el **{pct(res['tasa_no'])}**. Es decir, la renuncia es **{dec(razon)} veces** "
        "más frecuente en el primer grupo. La prueba indica que no es un resultado del azar. "
        "Ojo: es una **asociación**; los datos no demuestran que las horas extra sean la causa.")
    with st.expander("Ver detalle técnico (chi-cuadrado)"):
        st.write(f"chi² = {res['chi2']:.1f} con {res['gl']} grado de libertad; "
                 f"valor p = {res['p_chi']:.1e}; V de Cramér = {res['v']:.2f}.")

# ---------------------------------------------------------------- 4. Hallazgos
st.header("4. Hallazgos")
renuncian = df[df["Renuncia"] == "Sí"]
quedan = df[df["Renuncia"] == "No"]

st.subheader("¿Qué analicé?")
st.markdown(
    f"Revisé la información de **{miles(total)} empleados** de una empresa: su cargo, departamento, "
    "edad, años en la empresa, sueldo mensual, si hacen horas extra y si renunciaron. Son datos de "
    "ejemplo, no de una empresa real. Quise saber qué tienen en común las personas que se van.")

st.subheader("¿Qué encontré?")
st.markdown(
    f"Renunció el **{pct(tasa_total)}** de las personas, unas {round(tasa_total)} de cada 100. "
    f"Quienes se fueron ganaban menos (unos {miles(res['media_si'])} al mes frente a "
    f"{miles(res['media_no'])} de quienes se quedaron), eran más jóvenes "
    f"({dec(renuncian['Age'].mean())} años en promedio frente a {dec(quedan['Age'].mean())}) y "
    f"llevaban menos tiempo en la empresa ({dec(renuncian['YearsAtCompany'].mean())} años frente a "
    f"{dec(quedan['YearsAtCompany'].mean())}). Además, entre quienes hacen horas extra renunció el "
    f"{pct(res['tasa_si'])}, frente al {pct(res['tasa_no'])} de quienes no las hacen.")

st.subheader("¿Qué significa?")
st.markdown(
    "Las personas con sueldos bajos, de poca antigüedad y con horas extra son las que más se van. "
    "Pero esto **no demuestra que el sueldo o las horas extra sean la causa**.")
# Texto reescrito en el ejercicio T4-C (corrige la causalidad y la jerga del texto generado por la IA)
st.markdown(
    "En estos datos, el nivel del cargo y el sueldo van casi de la mano: mientras más alto es el cargo, "
    "más se gana (la relación es de 0,95 en una escala donde 1 significa que siempre ocurre así). "
    "Esto describe cómo están los empleados hoy; no demuestra que ascender a una persona le vaya a "
    "subir el sueldo en esa proporción, ni que otros factores pesen poco, porque aquí no se midieron. "
    "En la práctica, el sueldo y el nivel del cargo no se pueden separar fácilmente: al comparar los "
    "sueldos de quienes renuncian con los de quienes se quedan, conviene hacerlo dentro de un mismo nivel de cargo.")
st.markdown(
    "Además, los cargos de entrada pagan menos (unos 2.787 al mes frente a unos 5.502 del nivel siguiente) "
    "y tienen empleados más nuevos (3,9 años frente a 6,8), así que es posible que lo que pese sea el "
    "tipo de cargo y no solo el dinero. Y como los datos son de un solo momento, no se ve cuánto tardan "
    "en irse quienes hoy siguen en la empresa.")

st.subheader("¿Qué se recomendaría?")
st.markdown(
    "1. **Mirar primero** a los empleados jóvenes, de nivel de entrada y con sueldos bajos: es donde "
    "más renuncias hay.\n"
    "2. **Revisar la carga de horas extra**: donde son frecuentes, la renuncia casi se triplica.\n"
    "3. **Antes de subir sueldos de forma general**, repetir este análisis con datos reales de la "
    "empresa y separando por nivel de cargo, para saber si el sueldo es de verdad lo que pesa.")

st.caption("Los dos gráficos siguientes usan a todos los empleados (no cambian con los filtros).")
g1, g2 = st.columns(2)
with g1:
    fig, ax = nueva_fig(6, 4)
    valores = [res["tasa_no"], res["tasa_si"]]
    barras = ax.bar(["No hacen horas extra", "Hacen horas extra"], valores,
                    color=[COLORES["No"], COLORES["Sí"]])
    ax.bar_label(barras, labels=[pct(v) for v in valores], padding=3)
    ax.set_title("De cada 100 empleados, ¿cuántos renuncian?\nSegún si hacen horas extra")
    ax.set_ylabel("Renuncian (%)")
    ax.set_ylim(0, max(valores) * 1.2)
    st.pyplot(fig)
with g2:
    fig, ax = nueva_fig(6, 4)
    valores = [res["media_no"], res["media_si"]]
    barras = ax.bar(["Se quedan", "Renuncian"], valores, color=[COLORES["No"], COLORES["Sí"]])
    ax.bar_label(barras, labels=[miles(v) for v in valores], padding=3)
    ax.set_title("Sueldo mensual promedio de quienes\nse quedan y de quienes renuncian")
    ax.set_ylabel("Sueldo mensual (USD, datos de ejemplo)")
    ax.set_ylim(0, max(valores) * 1.2)
    st.pyplot(fig)

st.caption("Autor: José Luis Meléndez Gutiérrez · Programación para el análisis de datos · UNAD · "
           "Datos: IBM HR Analytics Employee Attrition & Performance (Kaggle), sintéticos.")
