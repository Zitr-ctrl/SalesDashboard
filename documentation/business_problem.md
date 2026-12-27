# Problema de Negocio y Alcance Analítico

## 1. Contexto Empresarial

Una empresa minorista en Estados Unidos comercializa productos de las categorías **Furniture**, **Office Supplies** y **Technology** en cuatro regiones nacionales (**West, East, Central, South**) para tres segmentos de clientes (**Consumer, Corporate, Home Office**). Aunque las ventas han crecido con fuerza entre 2014 y 2017 (`+51.50%` acumulado), la dirección carece de una solución integral de Business Intelligence que permita diagnosticar **dónde se genera y dónde se destruye la rentabilidad** a nivel de productos, territorios, clientes y niveles de descuento.

## 2. Planteamiento del Problema

A pesar de alcanzar **$2.30M en ventas totales**, el margen de rentabilidad operativo global se sitúa en **12.47% ($286.41K)**, muy por debajo del margen de **29.51%** obtenido en ventas sin descuento. Casi **1 de cada 5 líneas de transacción (18.71%)** genera pérdidas, y categorías completas (`Furniture` con `2.49%` de margen) junto con estados clave (`Texas`, `Ohio`, `Pennsylvania`, `Illinois`) operan con pérdidas netas significativas.

La dirección comercial necesita una solución interactiva en Power BI que permita:
1. Monitorear la evolución histórica de ventas, ganancias y crecimiento con definiciones de KPI estandarizadas.
2. Identificar productos y cuentas de clientes de alto volumen que erosionan el margen.
3. Cuantificar el impacto financiero de las políticas de descuentos por categoría y región.
4. Detectar picos estacionales para planificar inventario, logística y campañas promocionales.

## 3. Objetivos del Proyecto

### Objetivo General
Desarrollar una solución de Business Intelligence siguiendo buenas prácticas de modelado dimensional (*Star Schema*) y DAX para analizar el rendimiento comercial, detectar fugas de margen y formular recomendaciones respaldadas por datos para mejorar la rentabilidad.

### Objetivos Específicos
- Analizar la evolución histórica y mensual de ventas (`YoY`, `MoM`, `YTD`) y la estacionalidad comercial.
- Evaluar ingresos y márgenes por categoría, subcategoría y producto individual.
- Identificar productos con pérdidas y referencias de alto volumen pero baja rentabilidad.
- Evaluar el rendimiento por región, estado y ciudad para detectar territorios deficitarios.
- Analizar segmentos de clientes y cuentas principales combinando contribución en ventas y ganancia neta.
- Medir la relación empírica entre niveles de descuento y rentabilidad.

## 4. Preguntas de Negocio y Trazabilidad en el Dashboard

Cada visualización del dashboard de tres páginas responde directamente a una de las 12 preguntas clave de negocio:

| # | Pregunta de Negocio | KPI / Medida Principal | Página y Visualización |
|---|---|---|---|
| 1 | ¿Cuál es el total de ventas de la empresa? | `Total Sales` | Página 1 — Tarjetas KPI Ejecutivas |
| 2 | ¿Cuál es la ganancia total? | `Total Profit` | Página 1 — Tarjetas KPI Ejecutivas |
| 3 | ¿Cuál es el margen de rentabilidad? | `Profit Margin` | Página 1 — Tarjetas KPI Ejecutivas |
| 4 | ¿Cómo evolucionan las ventas mensualmente? | `Total Sales`, `Monthly Sales Growth`, `Sales LY` | Página 1 — Gráfico de líneas de evolución mensual |
| 5 | ¿Qué categorías generan mayores ingresos? | `Sales by Category`, `Total Sales` | Página 1 — Barras agrupadas por categoría |
| 6 | ¿Qué productos generan mayores ganancias? | `Total Profit`, `Product Ranking` | Página 2 — Top 10 productos por ganancias |
| 7 | ¿Qué productos generan pérdidas? | `Total Profit`, `Profit Margin` (filtro `< 0`) | Página 2 — Top productos con pérdidas |
| 8 | ¿Qué regiones tienen mejor rendimiento comercial? | `Total Sales`, `Total Profit`, `Profit Margin` | Página 1 y 3 — Comparativa regional y mapa geográfico |
| 9 | ¿Qué segmentos de clientes generan mayores ventas? | `Sales by Segment`, `Total Orders` | Página 1 y 3 — Gráfico de anillo y pedidos por segmento |
| 10 | ¿Cuáles son los clientes más importantes? | `Total Sales`, `Total Profit`, `Customer Ranking` | Página 3 — Tabla Top 10 clientes + Drillthrough |
| 11 | ¿Qué relación existe entre los descuentos y la rentabilidad? | `Average Discount`, `Total Sales`, `Total Profit` | Página 2 — Gráfico de dispersión Descuento vs. Margen |
| 12 | ¿Existen temporadas con mayor actividad comercial? | `Total Sales` por `Month` / `Quarter` | Página 1 — Evolución mensual con picos Q4 |

## 5. Supuestos y Restricciones Analíticas

- **Granularidad:** Cada fila del dataset corresponde a una **línea de producto dentro de un pedido**, no a un pedido independiente. Por ello, los indicadores de pedido (`Total Orders`, `Average Order Value`) deben utilizar siempre `DISTINCTCOUNT(FactSales[Order ID])`.
- **Ausencia de desglose de costos:** El dataset incluye `Sales`, `Discount` y `Profit`, pero no desglosa costos mayoristas (COGS), fletes ni devoluciones. Las conclusiones se restringen estrictamente a la evidencia empírica observada sin asumir causalidades no demostrables.
- **Cobertura geográfica:** Abarca 48 estados contiguos de EE.UU. más el Distrito de Columbia (`49` jurisdicciones; `Alaska` y `Hawaii` no figuran en el archivo fuente).
