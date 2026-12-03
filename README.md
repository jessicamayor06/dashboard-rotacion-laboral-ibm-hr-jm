# Análisis de rotación laboral – IBM HR Analytics

Dashboard interactivo desarrollado como extensión comunicativa del análisis exploratorio de datos (EDA) de la Tarea 3 del curso **Programación para el análisis de datos** de la Universidad Nacional Abierta y a Distancia (UNAD).

## Descripción del proyecto

Este proyecto presenta información del conjunto **IBM HR Analytics – Employee Attrition & Performance**, compuesto por 1.470 registros y 35 variables relacionadas con empleados, cargos, experiencia, ingresos y rotación laboral. El objetivo es comunicar los principales hallazgos del EDA a una audiencia no especializada en análisis de datos, mediante indicadores, filtros y visualizaciones interactivas.

El dashboard permite filtrar por departamento y rango de edad. Los indicadores, la tabla y los gráficos se actualizan según la selección. También presenta la comparación estadística de ingresos mensuales realizada en la Tarea 3 y una narrativa con hallazgos y recomendaciones para orientar futuras preguntas de gestión humana.

## Hallazgos principales

- En el dataset, 1.233 empleados (83,88 %) permanecen en la empresa y 237 (16,12 %) aparecen como empleados que la abandonaron.
- La correlación entre `MonthlyIncome` y `TotalWorkingYears` es aproximadamente 0,7729; se trata de una asociación positiva, no de una demostración de causalidad.
- El ingreso mensual promedio es 6.832,74 entre quienes permanecen y 4.787,09 entre quienes abandonaron.
- La prueba t de Welch del análisis original de Tarea 3 encontró una diferencia estadísticamente significativa entre ambos promedios (p = 4,43 × 10⁻¹³).
- Los resultados corresponden al dataset analizado y no deben generalizarse automáticamente a todas las organizaciones.

## Archivos del proyecto

```text
Tarea4_Dashboard_IBM_HR/
├── app.py
├── dataset.csv
├── requirements.txt
└── README.md
```

## Requisitos

- Python 3.10 o superior (recomendado).
- Las dependencias incluidas en `requirements.txt`.

## Instalación y ejecución local

1. Descarga o clona este repositorio.
2. Abre una terminal en la carpeta del proyecto.
3. Crea y activa un entorno virtual (recomendado).
4. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

5. Verifica que `dataset.csv` se encuentre en la misma carpeta que `app.py`.
6. Ejecuta el dashboard:

   ```bash
   streamlit run app.py
   ```

7. Abre en el navegador la dirección local que indique Streamlit (normalmente `http://localhost:8501`).

## Publicación en Streamlit Community Cloud

1. Publica este proyecto en un repositorio público de GitHub.
2. Accede a Streamlit Community Cloud con la cuenta vinculada a GitHub.
3. Selecciona **New app** y el repositorio correspondiente.
4. Configura `app.py` como archivo principal y despliega la aplicación.
5. Cuando la aplicación esté disponible, agrega aquí su dirección pública:

   **Dashboard publicado:** [Pegar aquí la URL de Streamlit Community Cloud]

## Evidencia visual

Agrega aquí al menos una captura de pantalla del dashboard funcionando una vez que se encuentre desplegado.

## Información académica

- **Estudiante:** Jessica Marcela Mayor Montenegro
- **Curso:** Programación para el análisis de datos
- **Código:** 203008069_27
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** 2/12/2026

## Fuente de los datos

IBM HR Analytics – Employee Attrition & Performance, conjunto de datos distribuido a través de Kaggle.
## Dashboard publicado

La aplicación interactiva se encuentra disponible en Streamlit Community Cloud:

[Consultar dashboard de rotación laboral](https://dashboard-rotacion-laboral-ibm-hr-jm-qsxdleykgyhcwp9uqxkepf.streamlit.app)

## Repositorio del proyecto

https://github.com/jessicamayor06/dashboard-rotacion-laboral-ibm-hr-jm
## Captura del dashboard

<img width="1907" height="757" alt="image" src="https://github.com/user-attachments/assets/de90a293-38f8-4d2b-8644-63478494950f" />

