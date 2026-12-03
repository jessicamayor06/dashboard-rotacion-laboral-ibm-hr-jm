from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats
import numpy as np


# -----------------------------------------------------------------------------
# Configuración general
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Rotación laboral | IBM HR Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

sns.set_theme(style="whitegrid", palette="colorblind")
DATA_PATH = Path(__file__).parent / "dataset.csv"


@st.cache_data(show_spinner="Cargando información de empleados...")
def load_data(path: str) -> pd.DataFrame:
    """Carga el dataset y valida las columnas necesarias para el dashboard."""
    data = pd.read_csv(path)
    required = [
        "Department",
        "Age",
        "Attrition",
        "MonthlyIncome",
        "TotalWorkingYears",
        "JobLevel",
        "OverTime",
        "JobSatisfaction",
        "WorkLifeBalance",
    ]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError(
            "El archivo no contiene las columnas requeridas: " + ", ".join(missing)
        )
    return data


def format_number(value: float, decimals: int = 2) -> str:
    """Formato numérico legible en español."""
    if pd.isna(value):
        return "No disponible"
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def make_attrition_chart(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    order = [value for value in ["No", "Yes"] if value in data["Attrition"].unique()]
    sns.countplot(data=data, x="Attrition", order=order, ax=ax)
    ax.set_title("Empleados que permanecen o salen de la empresa", pad=12)
    ax.set_xlabel("¿Abandonó la empresa?")
    ax.set_ylabel("Número de empleados")
    ax.set_xticklabels(["Permanecen" if x == "No" else "Abandonaron" for x in order])
    for container in ax.containers:
        ax.bar_label(container, fmt="%d", padding=3)
    fig.tight_layout()
    return fig


def make_income_boxplot(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    order = [value for value in ["No", "Yes"] if value in data["Attrition"].unique()]
    sns.boxplot(data=data, x="Attrition", y="MonthlyIncome", order=order, ax=ax)
    ax.set_title("Cómo se distribuyen los ingresos según la permanencia", pad=12)
    ax.set_xlabel("¿Abandonó la empresa?")
    ax.set_ylabel("Ingreso mensual")
    ax.set_xticklabels(["Permanecen" if x == "No" else "Abandonaron" for x in order])
    fig.tight_layout()
    return fig


def make_experience_scatter(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.scatterplot(
        data=data,
        x="TotalWorkingYears",
        y="MonthlyIncome",
        hue="Attrition",
        hue_order=["No", "Yes"],
        alpha=0.65,
        s=48,
        ax=ax,
    )
    ax.set_title("Experiencia laboral e ingreso mensual", pad=12)
    ax.set_xlabel("Años de experiencia laboral")
    ax.set_ylabel("Ingreso mensual")
    handles, labels = ax.get_legend_handles_labels()
    label_map = {"No": "Permanecen", "Yes": "Abandonaron"}
    ax.legend(handles, [label_map.get(label, label) for label in labels], title="Situación")
    fig.tight_layout()
    return fig


def welch_test(data: pd.DataFrame):
    """Prueba t de Welch y un IC del 95 % para No - Yes."""
    group_no = data.loc[data["Attrition"] == "No", "MonthlyIncome"].dropna().astype(float)
    group_yes = data.loc[data["Attrition"] == "Yes", "MonthlyIncome"].dropna().astype(float)

    if len(group_no) < 2 or len(group_yes) < 2:
        return None

    test = stats.ttest_ind(group_no, group_yes, equal_var=False)
    difference = group_no.mean() - group_yes.mean()

    var_no = group_no.var(ddof=1)
    var_yes = group_yes.var(ddof=1)
    se = np.sqrt(var_no / len(group_no) + var_yes / len(group_yes))
    numerator = (var_no / len(group_no) + var_yes / len(group_yes)) ** 2
    denominator = (
        (var_no / len(group_no)) ** 2 / (len(group_no) - 1)
        + (var_yes / len(group_yes)) ** 2 / (len(group_yes) - 1)
    )
    degrees_freedom = numerator / denominator
    critical_value = stats.t.ppf(0.975, degrees_freedom)
    ci_low = difference - critical_value * se
    ci_high = difference + critical_value * se

    return {
        "n_no": len(group_no),
        "n_yes": len(group_yes),
        "mean_no": group_no.mean(),
        "mean_yes": group_yes.mean(),
        "difference": difference,
        "t_statistic": test.statistic,
        "p_value": test.pvalue,
        "df": degrees_freedom,
        "ci_low": ci_low,
        "ci_high": ci_high,
    }


# -----------------------------------------------------------------------------
# Carga y filtros
# -----------------------------------------------------------------------------
st.title("Análisis de rotación laboral")
st.caption(
    "IBM HR Analytics – Employee Attrition & Performance | "
    "Información para apoyar conversaciones y decisiones de talento humano."
)

try:
    df = load_data(str(DATA_PATH))
except FileNotFoundError:
    st.error(
        "No se encontró dataset.csv. Verifica que el archivo CSV esté en la "
        "misma carpeta que app.py."
    )
    st.stop()
except Exception as error:
    st.error(f"No fue posible cargar el dataset: {error}")
    st.stop()

with st.sidebar:
    st.header("Filtros de consulta")
    departments = sorted(df["Department"].dropna().unique().tolist())
    selected_departments = st.multiselect(
        "Departamento",
        options=departments,
        default=departments,
        help="Selecciona uno o varios departamentos para actualizar el dashboard.",
    )

    min_age = int(df["Age"].min())
    max_age = int(df["Age"].max())
    selected_age_range = st.slider(
        "Rango de edad",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age),
        help="Los indicadores, la tabla y los gráficos se actualizan con este rango.",
    )

    st.caption("Los filtros se aplican a la exploración y a las visualizaciones.")

filtered_df = df[
    df["Department"].isin(selected_departments)
    & df["Age"].between(selected_age_range[0], selected_age_range[1])
].copy()

if filtered_df.empty:
    st.warning("No hay registros para los filtros seleccionados. Amplía la selección.")
    st.stop()

# -----------------------------------------------------------------------------
# Exploración de datos y métricas dinámicas
# -----------------------------------------------------------------------------
st.header("1. Exploración de datos")
st.write(
    "Consulta los registros y los indicadores del grupo seleccionado. "
    "Al cambiar los filtros del panel lateral, los resultados se actualizan."
)

mean_income = filtered_df["MonthlyIncome"].mean()
std_income = filtered_df["MonthlyIncome"].std()
record_count = len(filtered_df)
attrition_rate = (filtered_df["Attrition"].eq("Yes").mean() * 100)

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Empleados en la selección", f"{record_count:,}".replace(",", "."))
metric_col2.metric("Ingreso mensual promedio", format_number(mean_income))
metric_col3.metric("Desviación estándar del ingreso", format_number(std_income), help="Mide cuánto se dispersan los ingresos respecto al promedio del grupo seleccionado.")
metric_col4.metric("Abandono en la selección", f"{attrition_rate:.1f}%".replace(".", ","))

with st.expander("Ver tabla de datos filtrada", expanded=True):
    visible_columns = [
        "Age", "Department", "JobRole", "JobLevel",
        "Attrition", "MonthlyIncome", "TotalWorkingYears", "OverTime",
        "JobSatisfaction", "WorkLifeBalance",
    ]
    visible_columns = [column for column in visible_columns if column in filtered_df.columns]
    st.dataframe(
        filtered_df[visible_columns],
        width="stretch",
        hide_index=True,
    )
    st.caption(f"Se muestran {len(filtered_df):,} registros después de aplicar los filtros.".replace(",", "."))

# -----------------------------------------------------------------------------
# Visualizaciones dinámicas (tomadas de la Tarea 3)
# -----------------------------------------------------------------------------
st.header("2. Visualizaciones")
st.write(
    "Los gráficos permiten comparar la permanencia de los empleados, "
    "la distribución de sus ingresos y la relación entre experiencia e ingresos."
)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.subheader("Permanencia y salida de empleados")
    fig = make_attrition_chart(filtered_df)
    st.pyplot(fig, width="stretch", alt="Gráfico de barras con el número de empleados que permanecen o abandonaron la empresa.")
    plt.close(fig)

with chart_col2:
    st.subheader("Ingresos según permanencia")
    fig = make_income_boxplot(filtered_df)
    st.pyplot(fig, width="stretch", alt="Diagrama de caja que compara los ingresos mensuales de quienes permanecen y quienes abandonaron la empresa.")
    plt.close(fig)

st.subheader("Experiencia laboral e ingreso mensual")
fig = make_experience_scatter(filtered_df)
st.pyplot(fig, width="stretch", alt="Diagrama de dispersión que relaciona los años de experiencia laboral con el ingreso mensual y distingue la condición de permanencia.")
plt.close(fig)
st.caption(
    "La relación observada describe un patrón en los datos; no demuestra que "
    "la experiencia sea la causa directa de un mayor ingreso."
)

# -----------------------------------------------------------------------------
# Validación estadística: resultado general original de Tarea 3
# -----------------------------------------------------------------------------
st.header("3. Validación estadística")
st.info(
    "Este resultado corresponde al análisis original de Tarea 3 sobre los "
    "1.470 registros completos. Se mantiene fijo para no confundirlo con "
    "los subconjuntos que se generan al cambiar los filtros."
)

result = welch_test(df)
if result is None:
    st.warning("No hay suficientes observaciones en ambos grupos para realizar la prueba.")
else:
    stat_col1, stat_col2, stat_col3 = st.columns(3)
    stat_col1.metric("Ingreso promedio: permanecen", format_number(result["mean_no"]))
    stat_col2.metric("Ingreso promedio: abandonaron", format_number(result["mean_yes"]))
    stat_col3.metric("Diferencia promedio", format_number(result["difference"]))

    p_text = f"{result['p_value']:.2e}"
    st.markdown(f"**Resultado de la comparación:** p = `{p_text}`")
    st.markdown(
        f"**Intervalo estimado del 95 % para la diferencia de ingresos:** "
        f"{format_number(result['ci_low'])} a {format_number(result['ci_high'])}."
    )

    st.write(
        "En este conjunto de datos, el ingreso mensual promedio de quienes "
        "permanecen en la empresa es mayor que el de quienes la abandonaron. "
        "La diferencia es suficientemente marcada para ser poco compatible "
        "con la idea de que ambos grupos tengan el mismo promedio. Este resultado "
        "no demuestra que el ingreso sea la causa de la salida; pueden intervenir "
        "otros factores, como el cargo, las horas extra o las condiciones laborales."
    )

# -----------------------------------------------------------------------------
# Hallazgos y narrativa para audiencia no técnica (4 preguntas en orden)
# -----------------------------------------------------------------------------
st.header("4. Hallazgos y recomendaciones")

st.subheader("¿Qué analicé?")
st.write(
    "Se revisó información de 1.470 empleados de un conjunto de datos de "
    "recursos humanos. Se estudiaron características como edad, departamento, "
    "experiencia laboral, ingreso mensual y permanencia en la empresa. El objetivo "
    "es presentar patrones que ayuden a comprender la rotación del personal, "
    "sin asumir que una sola característica explica por sí misma la decisión de salir."
)

st.subheader("¿Qué encontré?")
st.write(
    "En los registros analizados, cerca de 16 de cada 100 empleados aparecen "
    "como personas que abandonaron la organización. También se observa que "
    "los empleados con más años de experiencia suelen presentar ingresos "
    "mensuales más altos. La medida estadística de esta relación fue de "
    "0,7729, lo que refleja una asociación positiva marcada dentro de los "
    "registros estudiados. Esto no significa que la experiencia, por sí sola, "
    "provoque un aumento salarial. El nivel del cargo y las responsabilidades "
    "también pueden influir. Al comparar los dos grupos, el ingreso promedio "
    "de quienes permanecen es de 6.832,74, mientras que el de quienes "
    "abandonaron es de 4.787,09."
)


st.subheader("¿Qué significa?")
st.write(
    "Estas diferencias indican que la experiencia y los ingresos son aspectos "
    "útiles para describir a los grupos, pero no permiten afirmar que un salario "
    "más bajo provoque la salida de un empleado. La decisión de permanecer o "
    "retirarse también puede relacionarse con las responsabilidades del cargo, "
    "las horas extra, la satisfacción laboral, el ambiente de trabajo y el "
    "equilibrio entre la vida personal y laboral."
)

st.subheader("¿Qué se recomendaría?")
st.write(
    "Se recomienda que el área de talento humano revise con mayor detalle las "
    "condiciones de los equipos que presentan más salidas, converse con los "
    "empleados sobre su carga de trabajo y sus oportunidades de crecimiento, y "
    "analice conjuntamente los horarios, las horas extra y la satisfacción laboral. "
    "También sería útil hacer seguimiento periódico a la rotación y contrastar "
    "estos resultados con información actual de la organización antes de tomar "
    "decisiones. Los datos disponibles ofrecen señales para investigar, no una "
    "explicación definitiva de las causas de salida."
)

st.subheader("Dos gráficos para acompañar los hallazgos")
st.caption("Estas dos visualizaciones presentan el panorama general de los 1.470 registros originales y no cambian con los filtros del panel lateral.")
narr_col1, narr_col2 = st.columns(2)
with narr_col1:
    fig = make_attrition_chart(df)
    st.pyplot(fig, width="stretch", alt="Resumen general de empleados que permanecen o abandonaron la empresa, considerando los 1.470 registros.")
    plt.close(fig)
with narr_col2:
    fig = make_experience_scatter(df)
    st.pyplot(fig, width="stretch", alt="Relación general entre años de experiencia laboral e ingreso mensual en el conjunto completo.")
    plt.close(fig)

st.caption(
    "Fuente: IBM HR Analytics – Employee Attrition & Performance. "
    "Los resultados describen el dataset analizado y no deben generalizarse "
    "automáticamente a todas las empresas."
)

st.divider()
st.caption("Dashboard académico elaborado para la Tarea 4 · Programación para el análisis de datos · UNAD")
