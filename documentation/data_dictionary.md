# Diccionario de Datos

## 1. Esquema del Archivo Fuente (`Sample - Superstore.csv`)

- **Formato:** CSV delimitado por comas, codificación `Windows-1252 (cp1252)`, saltos de línea CRLF.
- **Volumen original:** `9,994` filas × `21` columnas (`0` valores nulos; `1` registro duplicado exacto excluyendo `Row ID`).
- **Volumen limpio en staging:** `9,993` filas × `22` columnas (tras deduplicación y adición de `Shipping Days`).

| # | Columna | Tipo origen | Tipo objetivo | Valores únicos (limpio) | Nulos | Descripción y notas de calidad |
|---|---|---|---|---:|---:|---|
| 1 | `Row ID` | Entero | `Int64` | 9,993 | 0 | Correlativo de línea (`1`–`9,994`; se eliminó `3407` por duplicado exacto). |
| 2 | `Order ID` | Texto | `Text` | 5,009 | 0 | Código de pedido (`CA/US-YYYY-XXXXXX`). Un pedido puede tener varias líneas. |
| 3 | `Order Date` | Texto (`M/D/YYYY`) | `Date` | 1,237 | 0 | Fecha del pedido (`2014-01-03` a `2017-12-30`). Parseada con cultura `en-US`. |
| 4 | `Ship Date` | Texto (`M/D/YYYY`) | `Date` | 1,334 | 0 | Fecha de envío (`2014-01-07` a `2018-01-05`). Siempre `>= Order Date`. |
| 5 | `Ship Mode` | Texto | `Text` | 4 | 0 | Modalidad de entrega: `Standard Class`, `Second Class`, `First Class`, `Same Day`. |
| 6 | `Customer ID` | Texto | `Text` | 793 | 0 | Identificador único de cliente (`AA-10315`). Relación 1:1 estricta con `Customer Name`. |
| 7 | `Customer Name` | Texto | `Text` | 793 | 0 | Nombre completo del cliente (datos sintéticos de referencia). |
| 8 | `Segment` | Texto | `Text` | 3 | 0 | Segmento comercial: `Consumer`, `Corporate`, `Home Office`. |
| 9 | `Country` | Texto | `Text` | 1 | 0 | País de entrega (`United States` en todos los registros). |
| 10 | `City` | Texto | `Text` | 531 | 0 | Ciudad destino (`604` pares únicos `City + State`). |
| 11 | `State` | Texto | `Text` | 49 | 0 | Estado de EE.UU. o `District of Columbia` (`Alaska` y `Hawaii` ausentes). |
| 12 | `Postal Code` | Texto numérico | `Text` (5 dígitos) | 631 | 0 | Código ZIP de EE.UU. `438` filas tenían 4 dígitos; normalizado con ceros a la izquierda (`07002`). |
| 13 | `Region` | Texto | `Text` | 4 | 0 | Región comercial: `West`, `East`, `Central`, `South`. |
| 14 | `Product ID` | Texto | `Text` | 1,862 | 0 | Código SKU (`CAT-SUB-XXXXXXXX`). **32 códigos corresponden a 2 `Product Name` distintos.** |
| 15 | `Category` | Texto | `Text` | 3 | 0 | Categoría principal: `Furniture`, `Office Supplies`, `Technology`. |
| 16 | `Sub-Category` | Texto | `Text` | 17 | 0 | Subcategoría de producto (ej. `Copiers`, `Tables`, `Binders`, `Chairs`). |
| 17 | `Product Name` | Texto | `Text` | 1,850 | 0 | Nombre comercial del producto. Limpiado de `225` celdas con `\xa0` y espacios sobrantes. |
| 18 | `Sales` | Decimal | `Currency` | 5,825 | 0 | Venta neta de la línea en USD (`$0.44` a `$22,638.48`). Siempre `> 0`. |
| 19 | `Quantity` | Entero | `Int64` | 14 | 0 | Cantidad de unidades vendidas (`1` a `14`). Siempre `> 0`. |
| 20 | `Discount` | Decimal | `Decimal` (%) | 12 | 0 | Tasa de descuento aplicada (`0.00` a `0.80` en 12 niveles discretos). |
| 21 | `Profit` | Decimal | `Currency` | 7,287 | 0 | Ganancia o pérdida neta en USD (`-$6,599.98` a `+$8,399.98`). Se conservan `1,870` filas negativas. |

---

## 2. Tablas del Modelo Dimensional (Star Schema)

### `FactSales` (`9,993` filas)

| Columna | Tipo | Rol de clave | Formato | Descripción |
|---|---|---|---|---|
| `Row ID` | `Int64` | PK degenerada | Entero | Identificador único de línea |
| `Order ID` | `Text` | Dimensión degenerada | Texto | Código de pedido para conteo único (`DISTINCTCOUNT`) |
| `ProductKey` | `Int64` | FK → `DimProduct` | Oculta | Clave subrogada hacia `(Product ID, Product Name)` |
| `Product ID` | `Text` | Atributo de auditoría | Texto | Código SKU original para trazabilidad |
| `Customer ID` | `Text` | FK → `DimCustomer` | Oculta | Enlace a la dimensión de clientes |
| `GeographyKey` | `Int64` | FK → `DimGeography` | Oculta | Clave subrogada hacia la ubicación geográfica única |
| `Order Date` | `Date` | FK Activa → `DimDate` | `YYYY-MM-DD` | Fecha principal de análisis (relación activa) |
| `Ship Date` | `Date` | FK Inactiva → `DimDate` | `YYYY-MM-DD` | Fecha de envío (relación inactiva para `USERELATIONSHIP`) |
| `Ship Mode` | `Text` | Dimensión degenerada | Texto | Tipo de envío |
| `Shipping Days` | `Int64` | Métrica operativa | Entero | Días transcurridos `Ship Date - Order Date` (`0`–`7`) |
| `Sales` | `Currency` | Medida aditiva | `$#,##0.00` | Ingreso neto de la línea en USD |
| `Quantity` | `Int64` | Medida aditiva | `#,##0` | Unidades vendidas |
| `Discount` | `Decimal` | Tasa no aditiva | `0.0%` | Porcentaje de descuento aplicado (`0.00`–`0.80`) |
| `Profit` | `Currency` | Medida aditiva | `$#,##0.00` | Ganancia o pérdida neta en USD |

### `DimDate` (`1,826` filas — `2014-01-01` a `2018-12-31`)

| Columna | Tipo | Rol | Ordenar por | Descripción |
|---|---|---|---|---|
| `Date` | `Date` | PK (Tabla de fechas) | — | Fecha calendario continua |
| `Year` | `Int64` | Atributo | — | Año calendario (`2014`–`2018`) |
| `Quarter` | `Text` | Atributo | `Quarter Number` | Etiqueta de trimestre (`Q1`–`Q4`) |
| `Quarter Number` | `Int64` | Auxiliar orden | — | Número de trimestre (`1`–`4`) |
| `Month` | `Text` | Atributo | `Month Number` | Nombre completo del mes |
| `Month Short` | `Text` | Atributo | `Month Number` | Abreviatura de 3 letras del mes |
| `Month Number` | `Int64` | Auxiliar orden | — | Número de mes (`1`–`12`) |
| `Year Month` | `Text` | Atributo | `Year Month Sort` | Periodo (`2014-01` a `2018-12`) |
| `Year Month Sort` | `Int64` | Auxiliar orden | — | Entero de ordenamiento (`YYYYMM`, ej. `201711`) |

### `DimProduct` (`1,894` filas)

| Columna | Tipo | Rol | Descripción |
|---|---|---|---|
| `ProductKey` | `Int64` | PK subrogada | Clave entera única (`1`–`1,894`) |
| `Product ID` | `Text` | Clave de negocio | Código SKU original (`1,862` distintos) |
| `Product Name` | `Text` | Atributo | Nombre limpio del producto |
| `Category` | `Text` | Jerarquía Nivel 1 | `Furniture`, `Office Supplies`, `Technology` |
| `Sub-Category` | `Text` | Jerarquía Nivel 2 | 17 subcategorías de producto |

### `DimCustomer` (`793` filas)

| Columna | Tipo | Rol | Descripción |
|---|---|---|---|
| `Customer ID` | `Text` | PK natural | Código único de cliente |
| `Customer Name` | `Text` | Atributo | Nombre completo del cliente |
| `Segment` | `Text` | Atributo | `Consumer`, `Corporate`, `Home Office` |

### `DimGeography` (`632` filas)

| Columna | Tipo | Rol | Categoría de datos (Power BI) | Descripción |
|---|---|---|---|---|
| `GeographyKey` | `Int64` | PK subrogada | Sin categoría | Clave entera única (`1`–`632`) |
| `Country` | `Text` | Jerarquía Nivel 1 | `Country/Region` | `United States` |
| `Region` | `Text` | Jerarquía Nivel 2 | Sin categoría | `West`, `East`, `Central`, `South` |
| `State` | `Text` | Jerarquía Nivel 3 | `State or Province` | Estado / DC |
| `City` | `Text` | Jerarquía Nivel 4 | `City` | Ciudad de destino |
| `Postal Code` | `Text` | Jerarquía Nivel 5 | `Postal Code` | Código postal de 5 dígitos con cero inicial preservado |
