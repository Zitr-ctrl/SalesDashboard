# Especificación de Diseño del Dashboard Power BI

## 1. Identidad Visual y Estándares de Lienzo

- **Archivo Power BI implementado:** `powerbi/Retail_Sales_Dashboard.pbip` (`49` visualizaciones interactivas preconstruidas en las 5 páginas, generadas de forma reproducible con `scripts/build_pbip.py`).
- **Dimensiones del lienzo:** `1280 × 720 px` (formato panorámico 16:9 estándar)
- **Archivo de tema:** `powerbi/theme/retail_corporate_theme.json`
- **Fondo del lienzo:** Gris frío suave (`#F1F5F9`) con tarjetas blancas limpias (`#FFFFFF`, radio `8px`, borde `1px` `#E2E8F0`)
- **Paleta corporativa (semántica y accesible):**
  - Azul Marino Principal: `#0F2942` (encabezados, barras principales, KPI)
  - Azul Acero Secundario: `#1F5A8A` (series secundarias, comparativas regionales)
  - Verde Azulado Acento: `#0D9488` (crecimiento positivo / acentos)
  - Verde Rentable: `#1E8449` (`Profit Margin >= 10%`)
  - Ámbar Alerta: `#D97706` (`0% <= Profit Margin < 10%`)
  - Rojo Pérdida: `#C0392B` (`Profit < 0` / alertas de pérdida)
- **Tipografía:** `Segoe UI` / `Segoe UI Semibold` en todos los visuales; formatos numéricos consistentes (`$#,##0.00` o `$#,##0K/$M`, `0.0%`, `#,##0`).
- **Barra de navegación superior:** Altura `64px` en `#0F2942` con título, subtítulo (`Operaciones Retail EE.UU. 2014–2017`) y 3 botones de navegación (**Executive Overview** | **Product Performance** | **Customer & Regional Analysis**).

---

## 2. Página 1 — Executive Overview

**Objetivo:** Brindar a dirección una vista consolidada de ingresos, rentabilidad, crecimiento, desempeño regional, mezcla por categoría y participación por segmento.

### Barra de Filtros (Segmentadores sincronizados)
| Filtro | Columna | Estilo |
|---|---|---|
| Año | `DimDate[Year]` (filtrado `2014–2017`) | Mosaico / Desplegable |
| Región | `DimGeography[Region]` | Desplegable (selección múltiple) |
| Categoría | `DimProduct[Category]` | Desplegable |
| Segmento | `DimCustomer[Segment]` | Desplegable |

### Fila de KPIs (5 tarjetas ejecutivas de ancho uniforme)
1. **Total Sales:** `[Total Sales]` (`$2.30M`) + subtítulo `[Sales YoY %]` (`+20.4%` en 2017)
2. **Total Profit:** `[Total Profit]` (`$286.4K`) + subtítulo `[Profit YoY %]` (`+14.2%` en 2017)
3. **Profit Margin:** `[Profit Margin]` (`12.47%`) + color condicional con `[Profitability Status Color]`
4. **Total Orders:** `[Total Orders]` (`5,009`) + subtítulo `[Average Order Value]` (`$458.56 AOV`)
5. **Total Customers:** `[Total Customers]` (`793`) + subtítulo `[Average Discount]` (`15.6% Desc. Prom.`)

### Grilla Principal (2 filas × 2 columnas)
| Posición | Tipo de visual | Pregunta de negocio | Ejes / Valores | Formato clave |
|---|---|---|---|---|
| Fila 1 Izq. (65%) | **Gráfico de líneas / área** — *Evolución mensual de ventas y estacionalidad* | P4, P12 | X: `DimDate[Year Month]` (ordenado por `Year Month Sort`); Y: `[Total Sales]`; Tooltip: `[Sales LY]`, `[Monthly Sales Growth]`, `[Total Profit]` | Línea `#0F2942`, marcadores en picos de Q4 (sep/nov/dic) y línea de referencia promedio. |
| Fila 1 Der. (35%) | **Barras horizontales** — *Ventas y margen por región* | P8 | Y: `DimGeography[Region]`; X: `[Total Sales]`; Tooltip: `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Orden descendente (`West`, `East`, `Central`, `South`); resaltar el bajo margen de `Central` (`7.9%`). |
| Fila 2 Izq. (55%) | **Barras agrupadas** — *Ventas vs. Ganancias por categoría* | P5 | Y: `DimProduct[Category]`; X: `[Total Sales]` (`#0F2942`) y `[Total Profit]` (`#0D9488` / condicional) | Contrasta claramente `Furniture` (`$741.7K` ventas vs. `$18.5K` ganancia) frente a `Technology` y `Office Supplies`. |
| Fila 2 Der. (45%) | **Gráfico de anillo** — *Distribución de ventas por segmento* | P9 | Leyenda: `DimCustomer[Segment]`; Valores: `[Sales by Segment]`; Tooltip: `[Profit Margin]`, `[Average Order Value]` | `#0F2942` (Consumer 50.6%), `#1F5A8A` (Corporate 30.7%), `#0D9488` (Home Office 18.7%). |

---

## 3. Página 2 — Product Performance

**Objetivo:** Diagnosticar la rentabilidad a nivel de producto y subcategoría, detectar SKUs con alto volumen pero baja/negativa ganancia y evidenciar el punto de quiebre de los descuentos.

### Filtros
- `DimDate[Year]`, `DimProduct[Category]`, `DimProduct[Sub-Category]`, `DimGeography[Region]`

### Grilla de Visualizaciones
| Posición | Tipo de visual | Pregunta de negocio | Campos y filtros | Propósito analítico |
|---|---|---|---|---|
| Superior Izq. | **Barras horizontales** — *Top 10 productos por ventas* | P5, P6 | Y: `DimProduct[Product Name]`; X: `[Top 10 Products Sales]`; Tooltips: `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Filtra dinámicamente los 10 productos de mayor facturación respetando segmentadores y expone ítems de margen negativo o nulo (*Cisco TelePresence EX90*, *HON 5400 Chairs*). |
| Superior Centro | **Barras horizontales** — *Top 10 productos por ganancias* | P6 | Y: `DimProduct[Product Name]`; X: `[Top 10 Products Profit]`; Tooltips: `[Total Sales]`, `[Profit Margin]` | Destaca los motores de rentabilidad encabezados por *Canon imageCLASS 2200 Copier* (`$25.2K`). |
| Superior Der. | **Barras horizontales** — *Top 10 productos con pérdidas* | P7 | Y: `DimProduct[Product Name]`; X: `[Top 10 Loss Products]`; Tooltips: `[Total Sales]`, `[Average Discount]`, `[Profit Margin]` | Cuantifica dinámicamente las 10 mayores fugas de valor encabezadas por *Cubify CubeX 3D Printer Double Head* (`-$8,880`). |
| Inferior Izq. | **Matriz / Tabla jerárquica** — *Ventas y rentabilidad por categoría y subcategoría* | P5, P7 | Filas: `Product Hierarchy` (`Category` → `Sub-Category`); Valores: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Formato condicional resalta `Tables` (`-8.6%`), `Bookcases` (`-3.0%`) y `Supplies` (`-2.5%`). |
| Inferior Der. | **Gráfico de dispersión** — *Relación Descuentos, Ventas y Rentabilidad* | P11 | Detalles: `DimProduct[Sub-Category]` (o `Product Name`); X: `[Average Discount]`; Y: `[Profit Margin]`; Tamaño: `[Total Sales]`; Leyenda: `DimProduct[Category]` | Línea vertical de referencia en **20% de descuento** + horizontal en **0% margen** mostrando la zona de pérdida `>20%`. |

---

## 4. Página 3 — Customer & Regional Analysis

**Objetivo:** Evaluar el rendimiento geográfico, la rentabilidad por segmento y los clientes clave, habilitando navegación detallada mediante Drillthrough.

### Filtros
- `DimDate[Year]`, `DimCustomer[Segment]`, `DimGeography[Region]`

### Grilla de Visualizaciones
| Posición | Tipo de visual | Pregunta de negocio | Campos y configuración | Propósito analítico |
|---|---|---|---|---|
| Superior Izq. | **Mapa de burbujas (EE.UU.)** — *Distribución geográfica de ventas por estado* | P8 | Ubicación: `DimGeography[State]`; Leyenda: `DimGeography[Region]`; Tamaño: `[Total Sales]`; Tooltips: `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Muestra la distribución territorial y el contraste entre mercados líderes y deficitarios. |
| Superior Centro | **Columnas agrupadas** — *Ganancias por región* | P8 | X: `DimGeography[Region]`; Y: `[Total Profit]`; Tooltip: `[Total Sales]`, `[Profit Margin]`, `[Average Discount]` | Evidencia liderazgo de `West` (`$108.4K`) y `East` (`$91.5K`) frente a `Central` (`$39.7K`). |
| Superior Der. | **Barras horizontales** — *Pedidos por segmento* | P9 | Y: `DimCustomer[Segment]`; X: `[Total Orders]`; Tooltips: `[Sales by Segment]`, `[Profit Margin]`, `[Average Order Value]` | Contrasta volumen de pedidos (`Consumer`) frente a mayor margen y AOV (`Home Office`, `14.0%`). |
| Inferior Izq. | **Tabla interactiva** — *Top 10 clientes por ventas (con rentabilidad)* | P10 | Columnas: `[Customer Ranking]`, `DimCustomer[Customer Name]`, `Segment`, `[Total Orders]`, `[Top 10 Customers Sales]`, `[Total Profit]`, `[Profit Margin]` | Filtra dinámicamente el Top 10 de clientes y evidencia que el cliente `#1` en ventas (`Sean Miller`, `$25,043`) genera pérdida neta (`-$1,981`). |
| Inferior Der. | **Matriz con exploración (Drill-down)** — *Ventas y ganancias por estado y ciudad* | P8 | Filas: `DimGeography[State]` → `DimGeography[City]`; Valores: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Contrasta ciudades rentables (`NYC`, `Seattle`, `LA`) con ciudades deficitarias (`Philadelphia`, `Houston`, `Chicago`). **Clic derecho → Drillthrough → Regional Detail.** |

---

## 5. Páginas de Drillthrough (Páginas ocultas de detalle)

### A. `Customer Detail` (Campo Drillthrough: `DimCustomer[Customer Name]`)
- Botón **Volver** + título dinámico (`"Perfil de Cliente: " & SELECTEDVALUE(DimCustomer[Customer Name])`)
- **KPIs:** `Total Sales`, `Total Profit`, `Profit Margin`, `Total Orders`, `Average Discount`
- **Visuales:** Historial de pedidos (`Order ID`, `Order Date`, `Ship Mode`, `Category`, `Product Name`, `Sales`, `Discount`, `Profit`), barras de ventas por categoría y línea temporal de compras.

### B. `Regional Detail` (Campos Drillthrough: `DimGeography[Region]`, `DimGeography[State]`)
- Botón **Volver** + título dinámico
- **KPIs:** `Total Sales`, `Total Profit`, `Profit Margin`, `Loss-Making Lines %`, `Average Discount`
- **Visuales:** Tabla de desempeño por ciudad, margen por categoría y Top 5 productos más rentables vs. Top 5 productos con mayor pérdida en el territorio seleccionado.
