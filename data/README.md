# Información del Dataset y Gobernanza de Datos

## Fuente

- **Nombre del dataset:** Sample Superstore (`Sample - Superstore.csv`)
- **Plataforma:** Kaggle — [Superstore Dataset Final](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (derivado del conjunto de referencia comercial *Sample Superstore*)
- **Volumen original:** `9,994` líneas de producto × `21` columnas (`2.29 MB`, codificación `Windows-1252`)
- **Volumen analítico limpio:** `9,993` líneas de producto distribuidas en `5,009` pedidos únicos, `793` clientes y `1,894` productos únicos (fechas de pedido enero 2014 – diciembre 2017; fechas de envío hasta enero 2018)

## Política de Privacidad y Distribución

- Los archivos CSV crudos y procesados (`data/raw/` y `data/processed/`) están excluidos del control de versiones mediante `.gitignore` para mantener el repositorio ligero y cumplir buenas prácticas de gobernanza de datos (evitando redistribuir datasets de terceros o nombres similares a datos personales).
- El dataset contiene datos sintéticos/de referencia publicados con fines educativos y de portafolio bajo los términos de distribución de Kaggle. Revisa siempre las condiciones de licencia en la página de origen antes de cualquier uso comercial.

## Cómo Reproducirlo Localmente

1. Descarga `archive.zip` desde Kaggle: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
2. Extrae `Sample - Superstore.csv` en `data/raw/Sample - Superstore.csv`.
3. Elige cualquiera de los dos caminos ETL (ambos generan tablas Star Schema idénticas):
   - **Power BI Desktop (Power Query):** Configura el parámetro `pDataFilePath` con la ruta local a `data/raw/Sample - Superstore.csv` e importa los scripts M de `powerbi/power_query/`.
   - **Pipeline reproducible en Python:** Ejecuta:
     ```bash
     python scripts/etl_and_validate.py
     ```
     Esto genera las cinco tablas validadas del Star Schema en `data/processed/`:
     - `FactSales.csv` (`9,993` filas)
     - `DimDate.csv` (`1,826` filas)
     - `DimProduct.csv` (`1,894` filas)
     - `DimCustomer.csv` (`793` filas)
     - `DimGeography.csv` (`632` filas)
