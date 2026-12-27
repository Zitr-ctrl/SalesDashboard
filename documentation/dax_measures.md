# Documentación y Validación de Medidas DAX

Todas las **34 medidas DAX** se centralizan en una tabla independiente llamada **`_Measures`** (se usa el prefijo `_` porque `Measures` es una palabra reservada del motor Analysis Services / Power BI, y además la posiciona al inicio del panel de datos) y se agrupan en cuatro carpetas de visualización (*Display Folders*) para facilitar su mantenimiento. El código completo listo para copiar se encuentra en [measures.dax](../powerbi/dax/measures.dax) y ya viene cargado automáticamente en `powerbi/Retail_Sales_Dashboard.pbip`.

---

## 1. KPI Principales (`01. Core KPIs`)

| Medida | Expresión DAX | Formato | Valor Validado (2014–2017) |
|---|---|---|---|
| `Total Sales` | `SUM ( FactSales[Sales] )` | `$#,##0.00` | **$2,296,919.49** |
| `Total Profit` | `SUM ( FactSales[Profit] )` | `$#,##0.00` | **$286,409.08** |
| `Total Quantity` | `SUM ( FactSales[Quantity] )` | `#,##0` | **37,871** |
| `Total Orders` | `DISTINCTCOUNT ( FactSales[Order ID] )` | `#,##0` | **5,009** |
| `Total Customers` | `DISTINCTCOUNT ( FactSales[Customer ID] )` | `#,##0` | **793** |
| `Profit Margin` | `DIVIDE ( [Total Profit], [Total Sales], 0 )` | `0.00%` | **12.47%** |
| `Average Order Value` | `DIVIDE ( [Total Sales], [Total Orders], 0 )` | `$#,##0.00` | **$458.56** |
| `Average Discount` | `AVERAGE ( FactSales[Discount] )` | `0.00%` | **15.62%** |
| `Weighted Average Discount` | `DIVIDE ( SUMX ( FactSales, FactSales[Discount] * FactSales[Sales] ), [Total Sales], 0 )` | `0.00%` | **14.04%** |

> **¿Por qué usar `DISTINCTCOUNT` en `Total Orders`?** Porque `FactSales` tiene granularidad de **línea de producto** (`9,993` filas). Usar `COUNTROWS` duplicaría artificialmente el conteo de pedidos; `DISTINCTCOUNT(FactSales[Order ID])` garantiza conteos exactos y un `Average Order Value` correcto en cualquier contexto de filtro.

---

## 2. Inteligencia Temporal (`02. Time Intelligence`)

Requiere marcar `DimDate` como tabla de fechas oficial sobre `DimDate[Date]`.

| Medida | Propósito y Patrón DAX | Formato |
|---|---|---|
| `Sales LY` | `CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )` | `$#,##0` |
| `Sales YoY %` | Usa variables `VAR` + `DIVIDE` con validación `NOT ISBLANK` para evitar errores o `+100%` en el año base (`2014`). | `+0.0%;-0.0%;0.0%` |
| `Sales YTD` | `TOTALYTD ( [Total Sales], DimDate[Date] )` protegida con `IF ( NOT ISBLANK ( [Total Sales] ), ... )` para no proyectar línea plana en 2018. | `$#,##0` |
| `Previous Month Sales` | `CALCULATE ( [Total Sales], PREVIOUSMONTH ( DimDate[Date] ) )` | `$#,##0` |
| `Monthly Sales Growth` | Crecimiento mensual (MoM %) usando `VAR` + `DIVIDE` respecto a `[Previous Month Sales]`. | `+0.0%;-0.0%;0.0%` |
| `Profit LY` / `Profit YoY %` | Comparación interanual de ganancia usando `ABS(PriorYearProfit)` en el denominador para manejar correctamente cambios de signo. | `$#,##0` / `+0.0%` |

### Benchmarks Independientes de Validación Temporal (Verificados en Python)

#### Conciliación Anual (YoY)
| Año | `Total Sales` | `Sales LY` | `Sales YoY %` | `Total Profit` | `Profit Margin` |
|---|---:|---:|---:|---:|---:|
| 2014 | $483,966.13 | *(en blanco)* | *(en blanco)* | $49,556.03 | 10.24% |
| 2015 | $470,532.51 | $483,966.13 | -2.78% | $61,618.60 | 13.10% |
| 2016 | $609,205.60 | $470,532.51 | +29.47% | $81,795.17 | 13.43% |
| 2017 | $733,215.26 | $609,205.60 | +20.36% | $93,439.27 | 12.74% |

#### Muestra de Conciliación Mensual (2017)
| `Year Month` | `Total Sales` | `Previous Month Sales` | `Monthly Sales Growth` | `Sales YTD` |
|---|---:|---:|---:|---:|
| 2017-01 | $43,971.37 | $96,999.04 *(2016-12)* | -54.67% | $43,971.37 |
| 2017-02 | $20,301.13 | $43,971.37 | -53.83% | $64,272.51 |
| 2017-03 | $58,872.35 | $20,301.13 | +190.00% | $123,144.86 |
| 2017-09 | $87,866.65 | $63,120.89 | +39.20% | $453,161.19 |
| 2017-11 | $118,447.82 | $77,776.92 | +52.29% | $649,385.94 |
| 2017-12 | $83,829.32 | $118,447.82 | -29.23% | $733,215.26 |

---

## 3. Medidas de Productos, Clientes y Diagnóstico (`03` y `04`)

| Medida | Patrón DAX | Propósito de Negocio |
|---|---|---|
| `Product Ranking` / `Product Profit Ranking` | `RANKX ( ALLSELECTED ( DimProduct[Product Name] ), [Total Sales] / [Total Profit], , DESC, Dense )` | Ranking dinámico de productos por ventas y por ganancias respetando filtros activos; protegido con `HASONEVALUE` para no mostrar rango en totales. |
| `Top 10 Products Sales` / `Top 10 Products Profit` | `IF ( [Rank] <= 10 && NOT ISBLANK ( [Rank] ), [Measure] )` | Filtra dinámicamente los gráficos Top 10 de la Página 2 sin depender de filtros estáticos. |
| `Top 10 Loss Products` | `RANKX ( FILTER ( ALLSELECTED ( DimProduct[Product Name] ), [Total Profit] < 0 ), [Total Profit], , ASC, Dense )` | Aísla dinámicamente los 10 productos con mayores pérdidas netas en la Página 2. |
| `Customer Ranking` / `Top 10 Customers Sales` | `RANKX ( ALLSELECTED ( DimCustomer[Customer Name] ), [Total Sales], , DESC, Dense )` | Ranking dinámico y filtro Top 10 de clientes para la tabla de la Página 3 y el Drillthrough. |
| `Sales by Category` | `CALCULATE ( [Total Sales], KEEPFILTERS ( VALUES ( DimProduct[Category] ) ) )` | Ventas por categoría (`Technology: $836,154.03`, `Furniture: $741,718.42`, `Office Supplies: $719,047.03`). |
| `Profit by Category` | `CALCULATE ( [Total Profit], KEEPFILTERS ( VALUES ( DimProduct[Category] ) ) )` | Ganancia por categoría (`Technology: $145,454.95`, `Office Supplies: $122,490.80`, `Furniture: $18,463.33`). |
| `Sales by Segment` | `CALCULATE ( [Total Sales], KEEPFILTERS ( VALUES ( DimCustomer[Segment] ) ) )` | Ventas por segmento (`Consumer: $1,161,401.34`, `Corporate: $706,146.37`, `Home Office: $429,371.78`). |
| `Category Sales Share %` / `Segment Sales Share %` | `DIVIDE` sobre `ALLSELECTED` | Calcula la participación porcentual dinámica dentro de los filtros seleccionados. |
| `Loss-Making Lines` / `Loss-Making Lines %` | `CALCULATE ( COUNTROWS ( FactSales ), FactSales[Profit] < 0 )` | Frecuencia operativa de líneas en pérdida (`1,870` líneas / `18.71%`). |
| `Total Loss Amount` | `CALCULATE ( [Total Profit], FactSales[Profit] < 0 )` | Cuantifica la pérdida bruta acumulada en líneas negativas (`-$156,119.23`). |
| `High Discount Sales (>20%)` / `High Discount Profit (>20%)` | `CALCULATE ( ..., FactSales[Discount] > 0.20 )` | Aísla el punto de quiebre de descuentos (`$362,488.78` en ventas / `-$135,364.00` en pérdida neta). |
| `Profitability Status Color` | `SWITCH ( TRUE(), ... )` | Controla el formato condicional uniforme (Rojo `< 0%`, Ámbar `0%–10%`, Verde `>= 10%`). |

---

## 4. Buenas Prácticas de DAX Aplicadas

1. **Cero columnas calculadas para ratios:** `Profit Margin`, `Average Order Value` y `YoY %` son estrictamente medidas para garantizar agregación correcta en cualquier nivel jerárquico.
2. **División segura:** Todas las divisiones emplean `DIVIDE()` para prevenir errores de división por cero.
3. **Almacenamiento en variables (`VAR`):** Evita evaluar múltiples veces una misma medida base, mejorando el rendimiento del motor VertiPaq.
4. **Totales limpios:** Las medidas de ranking validan `HASONEVALUE()` para dejar en blanco la fila de Total.
5. **Validación independiente:** Cada resultado fue conciliado en `scripts/etl_and_validate.py` con discrepancia de `$0.00`.
