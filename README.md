<div align="center">

  # Calculadora de Interés Compuesto & Conversor Multi-Moneda

  **Aplicación web interactiva de proyección financiera y simulación de inversiones ajustada a tasas oficiales en tiempo real.**

  [![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
  [![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)

</div>

---

## Descripción del Proyecto

Esta herramienta está diseñada para simular la evolución temporal del capital mediante el interés compuesto, integrando el tipo de cambio oficial del **Banco Central de Venezuela (BCV)**. Permite evaluar proyectos de inversión analizando escenarios en **Dólares ($)**, **Euros (€)** y **Bolívares (VES)** de forma dinámica y simultánea.

---

## Características Principales

* **Integración de API en Tiempo Real:** Obtención automatizada de cotizaciones oficiales mediante endpoints de *DolarApi* con soporte para caché y modo de tolerancia a fallos (offline).
* **Métrica Adaptativa Multi-Moneda:** Ajuste instantáneo de unidades de entrada, cálculos de rendimiento y formateo regional según la divisa seleccionada.
* **Visualización de Datos:** Gráficos de barras apiladas mediante *Matplotlib* que desglosan la aportación del capital inicial versus el beneficio acumulado.
* **Desglose Tabular:** Estructura interactiva año a año que permite inspeccionar la proyección detallada con formato de moneda personalizado.
* **UI Customizada:** Interfaz estilizada con componentes HTML/CSS y tarjetas de resumen financiero.

---

## Arquitectura Tecnológica

| Componente | Tecnología / Librería | Función |
| :--- | :--- | :--- |
| **Frontend & UI** | Streamlit | Dashboard interactivo y componentes web |
| **Procesamiento** | Pandas | Modelado de datos y formateo de tablas |
| **Gráficos** | Matplotlib | Renderizado de diagramas de crecimiento |
| **API Client** | Requests | Consulta HTTP a endpoints financieros |

---

## Estructura del Repositorio

```text
├── Calculadora.py                 # Script principal del dashboard
├── requirements.txt               # Dependencias de Python para Streamlit Cloud
├── favicon.png                    # Icono personalizado para la pestaña del navegador
├── .gitignore                     # Archivos excluidos del control de versiones
└── README.md                      # Documentación del proyecto