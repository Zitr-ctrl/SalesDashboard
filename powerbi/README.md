# Guía de Implementación en Power BI Desktop (`Retail_Sales_Dashboard.pbip` / `.pbix`)

> **Apertura directa recomendada:** Este proyecto incluye el formato oficial **Power BI Project (`Retail_Sales_Dashboard.pbip`)**, que puedes abrir **con doble clic en Power BI Desktop** con todo el modelo Star Schema, los scripts Power Query (M), las 5 relaciones, las 3 jerarquías, el tema corporativo, las **34 medidas DAX** y las **49 visualizaciones interactivas** ya construidas en las 5 páginas.

## Opción A — Abrir Directamente con `.pbip` (Recomendado)

1. Haz doble clic en **`powerbi/Retail_Sales_Dashboard.pbip`** (o ábrelo desde **Power BI Desktop → Archivo → Abrir informe**).
2. Si moviste la carpeta o clonaste el repositorio en otra PC, ve a **Inicio → Transformar datos → Editar parámetros** y actualiza **`pDataFilePath`** con la ruta local a `data/raw/Sample - Superstore.csv`.
3. Haz clic en **Actualizar (Refresh)** para cargar los `9,993` registros validados en todas las visualizaciones.
4. Explora las 3 páginas principales (**Executive Overview**, **Product Performance**, **Customer & Regional Analysis**) y las 2 páginas ocultas de detalle (**Customer Detail**, **Regional Detail**), todas conectadas a las **34 medidas** de la tabla `_Measures`.
5. *(Opcional)* Si deseas compartir un único archivo binario, guarda una copia mediante **Archivo → Guardar como → `Retail_Sales_Dashboard.pbix`**.

---

## Opción B — Ensamblado Manual desde Cero

Si prefieres importar los scripts uno por uno, todos los activos fuente están disponibles de forma modular:

## Activos Incluidos

| Archivo / Carpeta | Propósito |
|---|---|
| `Retail_Sales_Dashboard.pbip` | **Proyecto Power BI listo para abrir** (apunta a `.SemanticModel` y `.Report`) |
| `Retail_Sales_Dashboard.SemanticModel/` | Modelo semántico completo (`model.bim` con ETL, Star Schema, relaciones y 34 medidas DAX en `_Measures`) |
| `Retail_Sales_Dashboard.Report/` | Capa de reporte (`report.json` con **49 visualizaciones interactivas** en 5 páginas y tema corporativo) |
| `power_query/stg_Superstore.m` | Consulta staging ETL (`cp1252`, fechas `en-US`, limpieza de texto, padding ZIP, deduplicación) |
| `power_query/DimDate.m` | Dimensión calendario continua `2014–2018` |
| `power_query/DimProduct.m` | Dimensión de productos con clave subrogada `ProductKey` (resuelve 32 colisiones de `Product ID`) |
| `power_query/DimCustomer.m` | Dimensión de clientes (`Customer ID`) |
| `power_query/DimGeography.m` | Dimensión geográfica con clave subrogada `GeographyKey` (resuelve colisión del ZIP `92024`) |
| `power_query/FactSales.m` | Tabla de hechos a nivel de línea de pedido con claves subrogadas y métricas numéricas |
| `dax/measures.dax` | Librería completa de 34 medidas DAX agrupadas en 4 carpetas |
| `theme/retail_corporate_theme.json` | Tema corporativo JSON para Power BI (paleta, tipografía, tarjetas y sombras) |
| `dashboard_design_spec.md` | Especificación de diseño de las 3 páginas principales y 2 páginas de Drillthrough |

---

## Pasos Exactos para Construir el `.pbix` en Power BI Desktop

### Paso 1: Configurar Opciones y Parámetro
1. Abre **Power BI Desktop** → **Archivo → Opciones y configuración → Opciones → Archivo actual → Carga de datos**.
2. **Desactiva** *Inteligencia de tiempo / Fecha y hora automáticas* (usaremos `DimDate`).
3. Haz clic en **Transformar datos** para abrir el Editor de Power Query.
4. Selecciona **Administrar parámetros → Nuevo parámetro**:
   - **Nombre:** `pDataFilePath`
   - **Tipo:** `Texto`
   - **Valor actual:** Ruta local completa a `data/raw/Sample - Superstore.csv`.

### Paso 2: Cargar los Scripts Power Query (M)
1. Para cada archivo `.m` en `powerbi/power_query/`, ve a **Nuevo origen → Consulta en blanco**, abre el **Editor avanzado**, pega el código M y renombra la consulta exactamente igual que el archivo (sin `.m`):
   - `stg_Superstore` → **Clic derecho → Desmarcar "Habilitar carga"** (solo staging).
   - `DimDate` (Habilitar carga)
   - `DimProduct` (Habilitar carga)
   - `DimCustomer` (Habilitar carga)
   - `DimGeography` (Habilitar carga)
   - `FactSales` (Habilitar carga)
2. Haz clic en **Cerrar y aplicar**.
   *(Atajo alternativo: también puedes cargar directamente los 5 CSV validados de `data/processed/` generados con `python scripts/etl_and_validate.py`.)*

### Paso 3: Configurar el Star Schema (Vista de Modelo)
1. En **Vista de Modelo**, verifica/crea las siguientes relaciones de dirección única (`1:*`):
   - `DimDate[Date]` (1) → `FactSales[Order Date]` (*) — **Activa**
   - `DimDate[Date]` (1) → `FactSales[Ship Date]` (*) — **Inactiva**
   - `DimProduct[ProductKey]` (1) → `FactSales[ProductKey]` (*) — **Activa**
   - `DimCustomer[Customer ID]` (1) → `FactSales[Customer ID]` (*) — **Activa**
   - `DimGeography[GeographyKey]` (1) → `FactSales[GeographyKey]` (*) — **Activa**
2. Clic derecho en `DimDate` → **Marcar como tabla de fechas** → elegir `DimDate[Date]`.
3. Configura **Ordenar por columna** en `DimDate`:
   - `Month` → `Month Number`
   - `Month Short` → `Month Number`
   - `Quarter` → `Quarter Number`
   - `Year Month` → `Year Month Sort`
4. Asigna **Categorías de datos** en `DimGeography` (`Country/Region`, `State or Province`, `City`, `Postal Code`).
5. Oculta las claves técnicas y foráneas en `FactSales` (`Row ID`, `ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`) y las columnas auxiliares de orden en `DimDate`.

### Paso 4: Crear la Tabla `_Measures` y Cargar Medidas DAX
1. **Inicio → Especificar datos** → nombra la tabla `_Measures` *(nota: `Measures` es palabra reservada del motor tabular)* → clic en **Cargar**.
2. Crea cada medida definida en `powerbi/dax/measures.dax` dentro de `_Measures`, asignando sus carpetas de visualización (`01. Core KPIs`, `02. Time Intelligence`, `03. Product & Customer Analysis`, `04. Profitability & Risk Diagnostics`) y formatos numéricos.
3. Elimina la columna vacía `Column1` de `_Measures` (el icono de la tabla cambiará automáticamente a calculadora).
4. Valida las tarjetas KPI contra los benchmarks de `documentation/dax_measures.md`:
   - `Total Sales` = `$2,296,919.49` | `Total Profit` = `$286,409.08` | `Profit Margin` = `12.47%` | `Total Orders` = `5,009` | `Total Customers` = `793`.

### Paso 5: Aplicar el Tema y Armar las Visualizaciones
1. **Ver → Temas → Examinar temas** → selecciona `powerbi/theme/retail_corporate_theme.json`.
2. Construye las 3 páginas principales (**Executive Overview**, **Product Performance**, **Customer & Regional Analysis**) y las 2 páginas ocultas de Drillthrough (**Customer Detail**, **Regional Detail**) siguiendo `powerbi/dashboard_design_spec.md`.
3. Guarda el archivo como `powerbi/Retail_Sales_Dashboard.pbix`.
4. Opcionalmente, exporta las capturas de las 3 páginas y reemplaza las vistas previas en `screenshots/`.
