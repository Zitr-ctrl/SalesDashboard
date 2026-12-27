# Capturas del Dashboard

Esta carpeta contiene las vistas previas de las tres páginas principales definidas en `powerbi/dashboard_design_spec.md`:

- `executive_overview.png` — Página 1: Executive Overview (tarjetas KPI, estacionalidad mensual, desempeño regional, categorías y segmentos)
- `product_performance.png` — Página 2: Product Performance (Top productos por ventas/ganancias/pérdidas, extremos de subcategorías y dispersión Descuento vs. Margen)
- `customer_analysis.png` — Página 3: Customer & Regional Analysis (polarización estatal, ganancias por región, pedidos por segmento, Top 10 clientes y ciudades clave)

## Nota de Generación y Reemplazo

Dado que los archivos binarios `.pbix` requieren Power BI Desktop para renderizarse de forma nativa, estas imágenes PNG (`1280 × 720`) fueron generadas programáticamente a partir de las tablas validadas del Star Schema (`data/processed/*.csv`) respetando exactamente la paleta corporativa (`powerbi/theme/retail_corporate_theme.json`) mediante `scripts/generate_dashboard_previews.py`.

Una vez que ensambles `powerbi/Retail_Sales_Dashboard.pbix` en Power BI Desktop siguiendo `powerbi/README.md`, puedes reemplazar estos archivos por capturas directas de Power BI Desktop conservando los mismos nombres para que `README.md` se actualice automáticamente.
