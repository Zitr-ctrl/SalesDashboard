# Documentación del Proceso ETL y Calidad de Datos

## 1. Arquitectura del Pipeline ETL

El proceso ETL sigue el patrón **Staging → Star Schema**, implementado de forma nativa en **Power Query (código M)** (ubicado en `powerbi/power_query/`) y replicado exactamente en Python (`scripts/etl_and_validate.py`) para ejecutar pruebas automáticas de calidad y conciliación.

1. **`stg_Superstore` (Consulta de Staging — Carga deshabilitada):** Extrae el CSV original, aplica codificación y cultura regional, limpia textos, estandariza códigos postales, elimina duplicados verificados y calcula `Shipping Days`.
2. **Consultas de Dimensiones (`DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`):** Referencian `stg_Superstore` para construir dimensiones deduplicadas con claves primarias o subrogadas limpias.
3. **Consulta de Hechos (`FactSales`):** Referencia `stg_Superstore` y ejecuta *Left Outer Joins* con `DimProduct` y `DimGeography` para reemplazar atributos descriptivos por claves subrogadas enteras de alto rendimiento.

---

## 2. Auditoría de Calidad y Reglas de Transformación

Cada hallazgo de calidad detectado en la Fase 1 se resolvió mediante una regla explícita y justificada:

| # | Problema detectado en origen | Evidencia | Regla de transformación aplicada | Justificación |
|---|---|---|---|---|
| 1 | **Codificación no UTF-8** | UTF-8 falla en el byte `0xA0` (pos. 2944); `624` caracteres no-ASCII (`cp1252`). | Fijar `Encoding = 1252` en `Csv.Document`. | Evita corrupción de texto (*mojibake*) en nombres de producto (`”`, `ö`, `ä`, `é`, `¾`). |
| 2 | **Fechas dependientes de cultura regional** | `Order Date` y `Ship Date` vienen en formato EE.UU. `M/D/YYYY` (`11/8/2016`). | Usar `Table.TransformColumnTypes(..., "en-US")`. | Evita errores o inversión de día/mes en Power BI Desktop configurado en español. |
| 3 | **Espacios ocultos y NBSP** | `427` espacios de no separación (`U+00A0`) y `16` espacios al inicio/fin en `Product Name`. | Reemplazar `Character.FromNumber(160)` por `" "`, colapsar espacios y aplicar `Text.Trim`. | Garantiza agrupaciones y cruces exactos sin duplicación visual. |
| 4 | **Códigos postales truncados** | `438` filas (`51` ZIP en NJ, MA, CT, etc.) perdieron el cero inicial (4 dígitos, ej. `7002`). | Importar `Postal Code` como `Text` y aplicar `Text.PadStart(_, 5, "0")`. | Restaura códigos ZIP válidos de 5 dígitos para geocodificación exacta en mapas. |
| 5 | **Residuos de punto flotante** | *HON 5400 Series Task Chairs* sumaba `5.68e-14` en lugar de `$0.00`. | Tipar `Sales` y `Profit` como `Currency.Type` (Decimal fijo, 4 decimales). | Elimina falsos positivos en filtros `Profit < 0` o `Profit = 0`. |
| 6 | **1 registro duplicado exacto** | `Row ID = 3406` y `3407` comparten los 20 atributos de negocio (`US-2014-150119`, `FUR-CH-10002965`, `Sales=$281.372`, `Qty=2`, `Discount=0.3`, `Profit=-$12.0588`). | Deduplicar por todas las columnas excepto `Row ID` (`Table.Distinct`). | Elimina la doble carga (`-$281.37` ventas, `+$12.06` ganancia; impacto `<0.012%`) **conservando** los 7 pares `(Order ID, Product ID)` legítimos con cantidades distintas. |
| 7 | **Ganancias negativas** | `1,870` registros limpios (`18.71%`) presentan `Profit < 0`. | **Se conservan al 100% sin alterar.** | Imprescindibles para responder las preguntas #7 (productos con pérdidas) y #11 (descuentos). |
| 8 | **Valores atípicos (Outliers)** | Pedidos corporativos de alto monto (ej. `$22,638.48`, pérdida de `-$6,599.98`). | **Se conservan al 100% sin alterar.** | Son transacciones reales de alto impacto comercial; eliminarlos sesgaría el análisis. |
| 9 | **Nulos y consistencia de fechas** | Revisión de las 21 columnas y `Ship Date >= Order Date`. | Verificados `0` nulos, `0` ventas/cantidades `<= 0` y `0` fechas invertidas. | Supera las compuertas de validación sin requerir imputación. |

---

## 3. Conciliación: Dataset Crudo vs. Dataset Limpio

| Métrica | Origen Crudo (`9,994` filas) | Star Schema Limpio (`9,993` filas) | Diferencia | Causa documentada |
|---|---:|---:|---:|---|
| Registros | 9,994 | 9,993 | -1 | Eliminación de duplicado exacto `Row ID = 3407` |
| Total Sales | $2,297,200.86 | $2,296,919.49 | -$281.37 (-0.012%) | Línea duplicada en pedido `US-2014-150119` |
| Total Profit | $286,397.02 | $286,409.08 | +$12.06 (+0.004%) | La línea duplicada tenía `-$12.06` de pérdida |
| Profit Margin | 12.47% | 12.47% | 0.00 pp | Sin variación |
| Total Quantity | 37,873 | 37,871 | -2 | La línea duplicada tenía `Quantity = 2` |
| Pedidos únicos | 5,009 | 5,009 | 0 | El pedido conserva sus demás líneas válidas |
| Clientes únicos | 793 | 793 | 0 | Sin variación |

---

## 4. Scripts de Power Query (M)

Todos los scripts productivos en lenguaje M se encuentran versionados en `powerbi/power_query/`:
- `stg_Superstore.m` — Extracción parametrizada y limpieza (`Carga deshabilitada`)
- `DimDate.m` — Dimensión calendario (`2014-01-01` a `2018-12-31`)
- `DimProduct.m` — Dimensión de productos con clave subrogada `ProductKey`
- `DimCustomer.m` — Dimensión de clientes por `Customer ID`
- `DimGeography.m` — Dimensión geográfica con clave subrogada `GeographyKey`
- `FactSales.m` — Tabla de hechos con claves subrogadas y métricas numéricas

## 5. Validaciones Automáticas Ejecutadas

Cada ejecución del pipeline (`scripts/etl_and_validate.py`) comprueba automáticamente:
- `0` valores nulos en todas las tablas de hechos y dimensiones.
- `100%` de códigos `Postal Code` con exactamente 5 dígitos numéricos.
- `0` caracteres `\xa0` o espacios al inicio/final restantes.
- `100%` de integridad referencial en `FactSales` (`0` claves huérfanas).
- `$0.00` de diferencia financiera entre staging y `FactSales`.
