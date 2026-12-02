# ¿Por qué renuncian los empleados? Dashboard interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ftspedrayzottsqcs3wkuj.streamlit.app/)

Dashboard interactivo hecho con **Streamlit** que comunica, a una audiencia no técnica, los resultados de un análisis exploratorio de datos (EDA) sobre la renuncia de empleados.

## Descripción del proyecto

El análisis parte del dataset **IBM HR Analytics Employee Attrition & Performance** (Kaggle): 1.470 empleados y 35 variables sobre cargo, departamento, edad, ingreso mensual, antigüedad, horas extra y si el empleado renunció. Es un dataset sintético creado por IBM con fines didácticos, sin valores faltantes. Se eligió porque la rotación de personal es un problema real y costoso para cualquier organización, y porque permite practicar un EDA completo con una variable de resultado clara (renuncia: sí o no).

Este dashboard es la extensión comunicativa del EDA desarrollado en la Tarea 3 del curso: mantiene los mismos datos y conclusiones, pero los presenta con filtros interactivos (departamento, horas extra, ingreso y edad), métricas que se actualizan al instante, cuatro gráficos, la validación estadística explicada sin jerga y una narrativa de hallazgos para tomadores de decisiones.

El tablero tiene cuatro secciones: **Exploración de datos** (tabla y métricas), **Visualizaciones**, **Validación estadística** (prueba t y chi-cuadrado, con el detalle técnico en un desplegable) y **Hallazgos** (qué analicé, qué encontré, qué significa y qué se recomendaría).

## Dashboard publicado

**Enlace:** https://ftspedrayzottsqcs3wkuj.streamlit.app/

## Captura de pantalla

![Dashboard funcionando](captura_dashboard.png)

![Sección de visualizaciones](captura_visualizaciones.png)

## Hallazgos principales del EDA

1. Renunció el **16,1 %** de los empleados (237 de 1.470).
2. Quienes renunciaron ganaban menos (ingreso medio de **4.787** frente a **6.833**), eran más jóvenes (33,6 frente a 37,6 años) y llevaban menos tiempo en la empresa (5,1 frente a 7,4 años); la diferencia de ingreso es estadísticamente significativa (prueba t, p < 0,001).
3. Entre quienes hacen **horas extra** la renuncia es del **30,5 %**, frente al **10,4 %** de quienes no las hacen: casi tres veces más (chi-cuadrado, p < 0,001).
4. El nivel del cargo y el ingreso mensual están casi superpuestos (correlación de 0,95), por lo que el ingreso puede reflejar en parte el nivel del cargo.
5. Son **asociaciones, no causas**: el dataset es sintético y de un solo momento, y no se controló por variables de confusión.

## Instalación y ejecución local

1. Clonar el repositorio y entrar a la carpeta:
   ```bash
   git clone https://github.com/Jomeg/dashboard-attrition-ibm-hr.git
   cd dashboard-attrition-ibm-hr
   ```
2. (Opcional) Crear y activar un entorno virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS / Linux
   ```
3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecutar la aplicación:
   ```bash
   streamlit run app.py
   ```
5. Abrir <http://localhost:8501> en el navegador.

## Archivos

| Archivo | Contenido |
|---|---|
| `app.py` | Código del dashboard (comentado) |
| `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Dataset (227 KB) |
| `requirements.txt` | Librerías necesarias |
| `captura_*.png` | Capturas del dashboard |

## Autor

**José Luis Meléndez Gutiérrez** · Maestría en Ciencia de Datos y Analítica · Programación para el análisis de datos (Tarea 4) · Universidad Nacional Abierta y a Distancia (UNAD) · 2 de diciembre de 2026.

Datos: IBM HR Analytics Employee Attrition & Performance, publicado en Kaggle (<https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset>).
