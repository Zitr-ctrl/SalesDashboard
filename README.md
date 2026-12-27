# Retail Sales Performance Analysis (Power BI y Business Intelligence)

![Power BI](https://img.shields.io/badge/Power%20BI-Star%20Schema%20%26%20DAX-F2C811?logo=powerbi&logoColor=black)
![Power Query M](https://img.shields.io/badge/ETL-Power%20Query%20(M)-217346)
![Python Validation](https://img.shields.io/badge/Validaci%C3%B3n-Python%203%20%2B%20Pandas-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/Licencia-MIT-0F2942)

## Descripción General

**Retail Sales Performance Analysis** es un proyecto integral de Business Intelligence que analiza cuatro años de operación comercial de una empresa minorista en Estados Unidos (`2014–2017`) a partir del dataset **Sample Superstore**. Más allá de la visualización, el proyecto demuestra buenas prácticas de ingeniería analítica: auditoría de calidad de datos, ETL reproducible en **Power Query (`M`)**, un modelo dimensional **Star Schema** que resuelve colisiones reales de claves, una librería de **34 medidas DAX** conciliadas independientemente en Python, un **Power BI Project (`.pbip`)** listo para abrir con **49 visualizaciones interactivas** en 3 páginas principales + 2 páginas de detalle y recomendaciones estratégicas respaldadas por evidencia.

---

## Problema Empresarial y Objetivos del Análisis

Entre 2014 y 2017, la empresa incrementó sus ventas anuales en **`+51.50%`** (`$484.0K` → `$733.2K`), pero su margen operativo global se mantuvo limitado en **`12.47%`** (`$286.41K` de ganancia sobre `$2.30M` en ventas), con un **`18.71%`** de líneas de pedido generando pérdidas.

### Objetivos Específicos
- Analizar la evolución histórica y mensual de ventas (`YoY`, `MoM`, `YTD`) y detectar temporadas pico.
- Evaluar ingresos y rentabilidad por categoría, subcategoría y producto individual.
- Identificar productos con pérdidas y artículos de alto volumen pero baja/nula rentabilidad.
- Analizar el rendimiento comercial por región, estado, ciudad, segmento y clientes principales.
- Cuantificar la relación entre descuentos y rentabilidad para proponer palancas concretas de recuperación de margen.

Alcance completo y matriz de trazabilidad de las 12 preguntas de negocio: [documentation/business_problem.md](documentation/business_problem.md).

---

## Dataset y Diccionario de Datos

- **Fuente:** [Sample Superstore Dataset (Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- **Volumen original:** `9,994` líneas de producto × `21` columnas (codificación `Windows-1252`)
- **Volumen analítico limpio:** `9,993` líneas de pedido | `5,009` pedidos únicos | `793` clientes | `1,894` productos únicos `(Product ID, Product Name)` | `49` jurisdicciones de EE.UU. (`48` estados contiguos + DC)
- **Cobertura temporal:** `Order Date` (`2014-01-03` – `2017-12-30`), `Ship Date` (`2014-01-07` – `2018-01-05`)

| Tabla | Rol | Filas | Clave Primaria | Columnas Principales |
|---|---|---:|---|---|
| `FactSales` | Tabla de Hechos (Nivel Línea) | 9,993 | `Row ID` | `Order ID`, `ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`, `Sales`, `Quantity`, `Discount`, `Profit` |
| `DimDate` | Dimensión Calendario | 1,826 | `Date` | `Date`, `Year`, `Quarter`, `Month`, `Month Number`, `Year Month`, `Year Month Sort` |
| `DimProduct` | Dimensión de Productos | 1,894 | `ProductKey` | `ProductKey`, `Product ID`, `Product Name`, `Category`, `Sub-Category` |
| `DimCustomer` | Dimensión de Clientes | 793 | `Customer ID` | `Customer ID`, `Customer Name`, `Segment` |
| `DimGeography` | Dimensión Geográfica | 632 | `GeographyKey` | `GeographyKey`, `Country`, `Region`, `State`, `City`, `Postal Code` |

Diccionario completo de columnas: [documentation/data_dictionary.md](documentation/data_dictionary.md) | Gobernanza del dataset: [data/README.md](data/README.md).

---

## Herramientas Tecnológicas

- **Power BI Desktop (`.pbip`):** Modelado dimensional, medidas DAX y reporte interactivo completo (49 visuales en 5 páginas).
- **Power Query (M):** Pipeline ETL parametrizado de Staging a Star Schema (`powerbi/power_query/*.m`).
- **DAX:** Tabla dedicada `_Measures` con 34 medidas validadas (`powerbi/dax/measures.dax`).
- **Tema JSON Corporativo:** Identidad visual uniforme (`powerbi/theme/retail_corporate_theme.json`).
- **Python (`pandas`, `numpy`):** Validación independiente del ETL y conciliación de KPIs (`scripts/etl_and_validate.py`).
- **Git y Markdown:** Control de versiones y documentación técnica.

---

## Proceso ETL y Calidad de Datos

La inspección inicial detectó seis riesgos clave de calidad y modelado, resueltos de forma documentada en Power Query (`M`):

1. **Recuperación de codificación (`cp1252`):** El CSV original falla bajo UTF-8 (`624` caracteres no-ASCII, incluidos `427` espacios de no separación `\xa0`). Se corrigió fijando `Encoding = 1252` y normalizando textos.
2. **Fechas independientes de configuración regional:** Se aplicó cultura `"en-US"` sobre fechas `M/D/YYYY` para evitar inversiones de día/mes en equipos en español (`0` registros con `Ship Date < Order Date`).
3. **Estandarización de códigos postales (5 dígitos):** Se restauraron los ceros iniciales perdidos en `438` filas del noreste de EE.UU. mediante `Text.PadStart(..., 5, "0")`.
4. **Precisión decimal fija (`Currency`):** Se tiparon `Sales` y `Profit` como `Currency.Type` para eliminar residuos de coma flotante (ej. `5.68e-14` frente a `$0.00`).
5. **Deduplicación justificada:** Se eliminó `1` registro duplicado exacto (`Row ID = 3407`, idéntico en los 20 atributos de negocio; impacto de `-0.012%` en ventas), conservando los `7` pares legítimos `(Order ID, Product ID)` con cantidades y montos distintos.
6. **Conservación de ganancias negativas y outliers:** Se mantuvieron intactas las `1,870` filas con `Profit < 0` (`18.71%`) y las transacciones B2B de alto valor para un análisis fiel de rentabilidad.

Documentación completa del ETL y conciliación: [documentation/etl_process.md](documentation/etl_process.md).

---

## Modelo de Datos (Star Schema)

El modelo implementa relaciones estrictas de uno a muchos (`1:*`) con filtrado en **dirección única** (`Dimensiones → FactSales`), resolviendo dos colisiones de claves reales encontradas en los datos:
- **Clave subrogada `ProductKey`:** Resuelve **`32` colisiones de `Product ID`** donde un mismo código SKU correspondía a dos nombres de producto distintos.
- **Clave subrogada `GeographyKey`:** Resuelve la colisión del código postal **`92024`** (asignado tanto a `San Diego` como a `Encinitas`, California).
- **`DimDate`:** Cubre `2014-01-01` a `2018-12-31` con relación **activa** hacia `Order Date` e **inactiva** hacia `Ship Date`.

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "Date -> Order Date (Activa)"
    DimDate ||..o{ FactSales : "Date -> Ship Date (Inactiva)"
    DimProduct ||--o{ FactSales : "ProductKey"
    DimCustomer ||--o{ FactSales : "Customer ID"
    DimGeography ||--o{ FactSales : "GeographyKey"
```

Documentación detallada del modelo: [documentation/data_model.md](documentation/data_model.md).

---

## KPI Desarrollados y Medidas DAX

Las 34 medidas residen en una tabla dedicada `_Measures` (se usa prefijo `_` porque `Measures` es palabra reservada en Analysis Services) agrupada en cuatro carpetas (`01. Core KPIs`, `02. Time Intelligence`, `03. Product & Customer Analysis`, `04. Profitability & Risk Diagnostics`) y fueron validadas independientemente en Python:

| Medida KPI | Valor Validado (2014–2017) | Notas |
|---|---:|---|
| `Total Sales` | **$2,296,919.49** | 2017 YoY: `+20.36%` (`$733,215.26`) |
| `Total Profit` | **$286,409.08** | 2017 YoY: `+14.24%` (`$93,439.27`) |
| `Profit Margin` | **12.47%** | `29.51%` en ventas sin descuento (`0%`) |
| `Total Quantity` | **37,871** | Promedio de `3.79` unidades por línea |
| `Total Orders` | **5,009** | `DISTINCTCOUNT(FactSales[Order ID])` |
| `Total Customers` | **793** | `19.5%` (`155`) generan pérdida neta |
| `Average Order Value` | **$458.56** | Mayor en `Home Office` (`$472.36`) |
| `Average Discount` | **15.62%** | `14.04%` ponderado por ventas |

Documentación DAX y conciliación temporal: [documentation/dax_measures.md](documentation/dax_measures.md) | Script DAX completo: [powerbi/dax/measures.dax](powerbi/dax/measures.dax).

---

## Capturas de Pantalla del Dashboard

> *Nota: El reporte interactivo completo (49 visuales en 5 páginas) está listo para abrirse directamente en Power BI Desktop mediante [powerbi/Retail_Sales_Dashboard.pbip](powerbi/Retail_Sales_Dashboard.pbip). Las imágenes siguientes corresponden a vistas previas 16:9 generadas directamente desde el Star Schema validado respetando el tema corporativo (`powerbi/theme/retail_corporate_theme.json`). Consulta [powerbi/README.md](powerbi/README.md) para más detalles.*

### 1. Executive Overview
![Executive Overview](screenshots/executive_overview.png)

### 2. Product Performance
![Product Performance](screenshots/product_performance.png)

### 3. Customer & Regional Analysis
![Customer and Regional Analysis](screenshots/customer_analysis.png)

---

## Principales Hallazgos

1. **Barrera crítica de descuentos `>20%` (`r = -0.8645`):** Las ventas a precio lleno (`0%`) logran un margen de **`+29.51%`** con `0%` de pérdidas, y los descuentos de `1%–20%` siguen siendo rentables (`+11.91%`). Por encima del **`20%`**, el `90.2%` (`21%–40%`) y el **`100.0%` (`>40%`)** de las líneas generan pérdidas, destruyendo **`-$135,364.00`** con solo `15.78%` de la facturación.
2. **Paradoja de `Furniture` (`2.49%` vs. `13.34%`):** `Furniture` aporta `32.29%` de las ventas (`$741.7K`), pero solo `6.45%` de la ganancia (`$18.5K`). Con descuentos `≤20%` alcanza **`+13.34%`** de margen (`+$72.9K`); los descuentos `>20%` borran **`-$54.5K`**, principalmente en `Tables` (`-$17.7K`, `-8.56%`) y `Bookcases` (`-$3.5K`).
3. **Trampas de alto volumen y productos deficitarios:** `306` de `1,894` productos (`16.2%`) acumulan pérdidas por **`-$77,092.02`**. Incluso artículos del Top 10 en ventas —como *Cisco TelePresence System EX90* (`$22.6K` ventas / `-$1.8K` ganancia) y *HON 5400 Task Chairs* (`$21.9K` / `$0.00`)— no generan rentabilidad.
4. **Polarización geográfica:** `West` (`14.94%`) y `East` (`13.49%`) aportan el `69.81%` de la utilidad, mientras `Central` cae a **`7.92%`** debido a un descuento promedio de `24.0%`. Diez estados operan con pérdida neta —liderados por `Texas` (`-$25.7K`), `Ohio` (`-$17.0K`), `Pennsylvania` (`-$15.6K`) e `Illinois` (`-$12.6K`), todos con descuentos promedio entre `32.5%` y `39.0%`.
5. **Rentabilidad asimétrica de clientes:** Aunque la concentración del Top 10 es baja (`6.70%`), el **cliente #1 en ventas** (*Sean Miller*, `$25,043`) acumula una **pérdida neta de `-$1,981`**, mientras el segmento `Home Office` registra el mejor margen (`14.05%`) y ticket promedio (`$472.36`).
6. **Estacionalidad concentrada en Q4:** `Q4` concentra el **`38.23%`** de las ventas anuales (`$878.1K`), y `septiembre + noviembre + diciembre` suman el **`42.90%`** del volumen. Noviembre alcanza el pico de ingresos (`$352.5K`), pero sufre compresión de margen (`10.06%`) frente a febrero (`17.23%`).

Análisis completo con evidencia y recomendaciones: [documentation/business_insights.md](documentation/business_insights.md).

---

## Conclusiones

El principal desafío de rentabilidad de la empresa **no es la demanda, sino la gobernanza de descuentos**. Establecer un **tope de descuento del 20%** para ventas estándar (y `15%` en `Furniture`), revisar precios y surtido en **Tables, Bookcases y Machines de alto ticket**, estandarizar las políticas regionales en **TX, OH, PA e IL**, y alinear incentivos comerciales hacia el **margen neto** permitiría recuperar decenas de miles de dólares en utilidad operativa sin frenar el crecimiento.

---

## Instrucciones para Reproducir el Proyecto

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/<tu-usuario>/retail-sales-performance.git
   cd retail-sales-performance
   ```
2. **Descargar el dataset original:**
   Descarga `Sample - Superstore.csv` desde [Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) y guárdalo en `data/raw/Sample - Superstore.csv`.
3. **Ejecutar el ETL y la validación automática (opcional):**
   ```bash
   python scripts/etl_and_validate.py
   ```
   Genera las cinco tablas limpias del Star Schema en `data/processed/` y concilia cada benchmark de DAX.
4. **Abrir el dashboard interactivo en Power BI Desktop:**
   Abre directamente `powerbi/Retail_Sales_Dashboard.pbip` en Power BI Desktop (incluye todo el ETL en Power Query, el Star Schema, las 5 relaciones, el tema corporativo, las 34 medidas DAX y las 49 visualizaciones interactivas), actualiza el parámetro `pDataFilePath` si cambiaste de ruta y haz clic en **Actualizar (Refresh)**. Consulta [powerbi/README.md](powerbi/README.md) para instrucciones detalladas o para exportar a `.pbix`.

---

## Estructura del Proyecto

```text
retail-sales-performance/
├── data/
│   └── README.md
├── powerbi/
│   ├── Retail_Sales_Dashboard.pbip
│   ├── Retail_Sales_Dashboard.SemanticModel/
│   ├── Retail_Sales_Dashboard.Report/
│   ├── README.md
│   ├── dashboard_design_spec.md
│   ├── power_query/
│   │   ├── stg_Superstore.m
│   │   ├── DimDate.m
│   │   ├── DimProduct.m
│   │   ├── DimCustomer.m
│   │   ├── DimGeography.m
│   │   └── FactSales.m
│   ├── dax/
│   │   └── measures.dax
│   └── theme/
│       └── retail_corporate_theme.json
├── documentation/
│   ├── business_problem.md
│   ├── data_dictionary.md
│   ├── etl_process.md
│   ├── data_model.md
│   ├── dax_measures.md
│   └── business_insights.md
├── scripts/
│   ├── build_pbip.py
│   ├── etl_and_validate.py
│   ├── generate_dashboard_previews.py
│   └── render_previews.ps1
├── screenshots/
│   ├── README.md
│   ├── executive_overview.png
│   ├── product_performance.png
│   └── customer_analysis.png
├── .gitignore
├── LICENSE
└── README.md
```

## Licencia

El código, medidas DAX, scripts Power Query y documentación de este proyecto se distribuyen bajo la [Licencia MIT](LICENSE). Los derechos del dataset pertenecen a su fuente original en Kaggle.
