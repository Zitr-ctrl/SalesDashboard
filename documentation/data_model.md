# Modelo Dimensional de Datos (Star Schema)

## 1. Arquitectura General

El modelo semántico de Power BI implementa una arquitectura **Star Schema** centrada en la tabla de hechos `FactSales`, rodeada por cuatro dimensiones conformadas (`DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`) y una tabla independiente `_Measures` (se utiliza prefijo `_` porque `Measures` es palabra reservada en Analysis Services) para organizar todas las medidas DAX.

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "Date (1) -> Order Date (*)[Activa]"
    DimDate ||..o{ FactSales : "Date (1) -> Ship Date (*)[Inactiva]"
    DimProduct ||--o{ FactSales : "ProductKey (1) -> ProductKey (*)"
    DimCustomer ||--o{ FactSales : "Customer ID (1) -> Customer ID (*)"
    DimGeography ||--o{ FactSales : "GeographyKey (1) -> GeographyKey (*)"

    FactSales {
        int Row_ID PK
        string Order_ID
        int ProductKey FK
        string Product_ID
        string Customer_ID FK
        int GeographyKey FK
        date Order_Date FK
        date Ship_Date FK
        string Ship_Mode
        int Shipping_Days
        currency Sales
        int Quantity
        decimal Discount
        currency Profit
    }

    DimDate {
        date Date PK
        int Year
        string Quarter
        int Quarter_Number
        string Month
        string Month_Short
        int Month_Number
        string Year_Month
        int Year_Month_Sort
    }

    DimProduct {
        int ProductKey PK
        string Product_ID
        string Product_Name
        string Category
        string Sub_Category
    }

    DimCustomer {
        string Customer_ID PK
        string Customer_Name
        string Segment
    }

    DimGeography {
        int GeographyKey PK
        string Country
        string Region
        string State
        string City
        string Postal_Code
    }
```

---

## 2. Especificación de Relaciones

| Tabla origen (Muchos) | Columna | Tabla destino (Uno) | Columna | Cardinalidad | Dirección de filtro | Activa | Propósito |
|---|---|---|---|---|---|---|---|
| `FactSales` | `Order Date` | `DimDate` | `Date` | Muchos a Uno (`*:1`) | Única (`DimDate → FactSales`) | **Sí** | Análisis comercial principal e inteligencia temporal |
| `FactSales` | `Ship Date` | `DimDate` | `Date` | Muchos a Uno (`*:1`) | Única (`DimDate → FactSales`) | No | Análisis por fecha de envío mediante `USERELATIONSHIP` |
| `FactSales` | `ProductKey` | `DimProduct` | `ProductKey` | Muchos a Uno (`*:1`) | Única (`DimProduct → FactSales`) | **Sí** | Rendimiento por categoría, subcategoría y producto |
| `FactSales` | `Customer ID` | `DimCustomer` | `Customer ID` | Muchos a Uno (`*:1`) | Única (`DimCustomer → FactSales`) | **Sí** | Análisis de segmentos y cuentas de clientes |
| `FactSales` | `GeographyKey` | `DimGeography` | `GeographyKey` | Muchos a Uno (`*:1`) | Única (`DimGeography → FactSales`) | **Sí** | Análisis por región, estado, ciudad y código postal |

---

## 3. Decisiones Críticas de Modelado y Justificación

### A. ¿Por qué usar la clave subrogada `ProductKey` en lugar de `Product ID`?
Durante el perfilado de dependencias funcionales en la Fase 1, se detectó que **32 códigos `Product ID` están asignados a dos nombres de producto completamente distintos** (por ejemplo, `FUR-FU-10004848` identifica tanto a *"Howard Miller 13-3/4" Diameter Brushed Chrome Round Wall Clock"* como a *"DAX Solid Wood Frames"*).
- **Riesgo de usar `Product ID` directamente:** Power BI rechazaría la relación `1:*` o forzaría a deduplicar por `Product ID`, perdiendo nombres reales de productos y distorsionando los gráficos de *Top 10 productos* y *Productos con pérdidas*.
- **Solución:** `DimProduct` genera la clave subrogada entera `ProductKey` sobre combinaciones únicas `(Product ID, Product Name)` (`1,894` filas), conservando `Product ID` como atributo analítico y garantizando relaciones `1:*` limpias.

### B. ¿Por qué usar la clave subrogada `GeographyKey` en lugar de `Postal Code`?
Se verificó que el código postal **`92024` (California)** pertenece tanto a **`San Diego`** como a **`Encinitas`**.
- **Solución:** `DimGeography` incorpora la clave subrogada `GeographyKey` sobre la combinación única `(Country, Region, State, City, Postal Code)` (`632` filas), evitando relaciones muchos-a-muchos y manteniendo intacta la jerarquía geográfica.

### C. ¿Por qué `DimDate` abarca `2014-01-01` a `2018-12-31`?
- `Order Date` abarca de `2014-01-03` a `2017-12-30`, mientras que `Ship Date` llega hasta `2018-01-05`.
- Las funciones de inteligencia temporal en DAX (`SAMEPERIODLASTYEAR`, `TOTALYTD`, `PREVIOUSMONTH`) exigen **años calendario completos y continuos sin huecos**. Cubrir hasta `2018-12-31` garantiza integridad referencial tanto en la relación activa (`Order Date`) como en la inactiva (`Ship Date`).
- **Configuración en Power BI Desktop:** Marcar `DimDate` como **Tabla de fechas** oficial en `DimDate[Date]`, desactivar *Fecha y hora automáticas* (*Auto Date/Time*) y configurar **Ordenar por columna**:
  - `DimDate[Month]` → `DimDate[Month Number]`
  - `DimDate[Month Short]` → `DimDate[Month Number]`
  - `DimDate[Quarter]` → `DimDate[Quarter Number]`
  - `DimDate[Year Month]` → `DimDate[Year Month Sort]`

### D. Dirección de filtrado única y prevención de ambigüedades
- Todas las relaciones emplean filtrado **en dirección única** (`Dimensiones → FactSales`). Se evita el filtrado bidireccional para prevenir rutas ambiguas y maximizar el rendimiento del motor VertiPaq.
- Las claves foráneas en `FactSales` (`ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`) y las columnas técnicas de ordenamiento (`Row ID`, `Quarter Number`, `Month Number`, `Year Month Sort`) se **ocultan en la vista de informe** para que el usuario filtre exclusivamente desde las dimensiones.
- **Jerarquías recomendadas en Vista de Modelo:**
  - `Product Hierarchy` (`DimProduct`): `Category` → `Sub-Category` → `Product Name`
  - `Geography Hierarchy` (`DimGeography`): `Country` → `Region` → `State` → `City` → `Postal Code`
  - `Calendar Hierarchy` (`DimDate`): `Year` → `Quarter` → `Month` → `Date`

---

## 4. Resumen de Validación del Modelo

| Tabla | Filas | Clave Primaria | Validación de Unicidad | Claves Huérfanas en `FactSales` |
|---|---:|---|---|---:|
| `FactSales` | 9,993 | `Row ID` | APROBADO (`9,993` únicas) | — |
| `DimDate` | 1,826 | `Date` | APROBADO (`1,826` continuas) | `0` (`Order Date` y `Ship Date`) |
| `DimProduct` | 1,894 | `ProductKey` | APROBADO (`1,894` únicas) | `0` |
| `DimCustomer` | 793 | `Customer ID` | APROBADO (`793` únicas) | `0` |
| `DimGeography` | 632 | `GeographyKey` | APROBADO (`632` únicas) | `0` |
