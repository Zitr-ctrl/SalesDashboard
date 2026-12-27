# Hallazgos de Negocio y Recomendaciones Estratégicas

> **Nota de Rigor Analítico:** Todos los hallazgos presentados se obtuvieron exclusivamente del modelo dimensional validado (`9,993` líneas de pedido, `5,009` pedidos únicos, `2014–2017`). Dado que el dataset no desglosa costos unitarios (COGS), fletes ni devoluciones, las interpretaciones reflejan estrictamente asociaciones empíricas demostrables sin atribuir causalidades no comprobadas.

---

## Resumen Ejecutivo de Hallazgos

| # | Área de Hallazgo | Indicador Clave | Impacto / Oportunidad Financiera |
|---|---|---|---|
| 1 | **Barrera Crítica de Descuento (`>20%`)** | `r = -0.8645` (Descuento vs. Margen por línea) | Las líneas con descuento `>20%` destruyen **`-$135,364.00`** (`100%` pérdida sobre `40%`) |
| 2 | **Paradoja de Margen en `Furniture`** | `32.29%` de ventas vs. `6.45%` de ganancia | Margen de `+13.34%` con desc. `≤20%` vs. `-27.95%` con desc. `>20%` (`-$54,465.70`) |
| 3 | **Productos en Pérdida y Trampas de Volumen** | `306 / 1,894` SKUs (`16.2%`) en pérdida neta | Pérdida acumulada de **`-$77,092.02`**; incluye productos del Top 10 de ventas |
| 4 | **Polarización Geográfica** | `10 / 49` estados con pérdida neta | Los 4 peores estados (TX, OH, PA, IL) pierden **`-$70,856.52`** (desc. prom. `32.5%–39.0%`) |
| 5 | **Asimetría de Rentabilidad en Clientes** | Cliente `#1` en ventas pierde `-$1,980.74` | `155 / 793` clientes (`19.5%`) son deficitarios; baja concentración Top 10 (`6.70%`) |
| 6 | **Expansión Multianual y Estacionalidad Q4** | `+51.50%` crecimiento en ventas (2014–2017) | Q4 concentra **`38.23%`** de las ventas; sep, nov y dic suman **`42.90%`** |

---

## Hallazgo 1: Los descuentos superiores al 20% destruyen sistemáticamente la rentabilidad

1. **Descripción del hallazgo:**
   Existe un punto de quiebre abrupto en la rentabilidad en cuanto el descuento supera el **20%**. Las operaciones sin descuento alcanzan casi un 30% de margen con cero pérdidas, mientras que los descuentos por encima del 20% generan pérdidas generalizadas y no muestran correlación positiva con mayores ventas por transacción (`r = -0.0282`).

2. **Indicador que lo respalda:**
   - Correlación de Pearson `Discount` vs. margen por línea (`Profit/Sales`): **`-0.8645`**
   - `Profit Margin` por banda de descuento y `Loss-Making Lines %`

3. **Evidencia obtenida del dataset:**
   | Banda de Descuento | Líneas | Ventas ($) | % Ventas | Ganancia ($) | Margen (%) | % Líneas en Pérdida |
   |---|---:|---:|---:|---:|---:|---:|
   | `0%` (Precio lleno) | 4,798 | $1,087,908.47 | 47.36% | +$320,987.60 | +29.51% | **0.00%** |
   | `1%–20%` | 3,803 | $846,522.17 | 36.85% | +$100,785.47 | +11.91% | 13.75% |
   | `21%–40%` | 459 | $233,856.51 | 10.18% | **-$35,805.41** | **-15.31%** | **90.20%** |
   | `> 40%` (`45%–80%`) | 933 | $128,632.34 | 5.60% | **-$99,558.59** | **-77.40%** | **100.00%** |

   En conjunto, las `1,392` líneas con `Discount > 20%` representan solo el `15.78%` de los ingresos (`$362,488.78`), pero destruyen **`-$135,364.00`** de ganancia neta, reduciendo en casi un tercio los `$421,773.08` generados en ventas con descuento `≤20%`.

4. **Interpretación empresarial:**
   Otorgar descuentos superiores al 20% perfora el piso de margen bruto en casi todo el catálogo. Lejos de impulsar un crecimiento rentable, las rebajas agresivas (`50%–80%`) convierten directamente facturación en pérdida operativa.

5. **Recomendación de negocio:**
   - Establecer una **política comercial con tope máximo de descuento del 20%** para la fuerza de ventas, exigiendo aprobación financiera para cualquier excepción.
   - Sustituir descuentos masivos del `50%–80%` (especialmente en `Binders` y `Machines`) por paquetes (*bundles*) o escalas por volumen validadas contra costo unitario.

---

## Hallazgo 2: `Furniture` aporta casi un tercio de las ventas pero solo el 6.45% de la ganancia

1. **Descripción del hallazgo:**
   Mientras `Technology` (`17.40%` margen) y `Office Supplies` (`17.04%` margen) generan conjuntamente el **93.55%** de la utilidad total, `Furniture` factura `$741,718.42` (`32.29%` de las ventas) pero aporta apenas `$18,463.33` (`2.49%` de margen). Sin embargo, el desglose por descuento demuestra que su debilidad está fuertemente asociada al exceso de descuentos.

2. **Indicador que lo respalda:**
   - `Sales by Category`, `Profit by Category`, `Profit Margin` y `Loss-Making Lines %`

3. **Evidencia obtenida del dataset:**
   - **Technology:** `$836,154.03` ventas | `$145,454.95` ganancia (`50.79%` del total, margen `17.40%`). Destaca `Copiers` (`$55,617.82`, margen `37.20%`, `0` pérdidas).
   - **Office Supplies:** `$719,047.03` ventas | `$122,490.80` ganancia (`42.77%` del total, margen `17.04%`). `Paper` (`43.39%`), `Labels` (`44.42%`) y `Envelopes` (`42.27%`) registran `0` líneas en pérdida.
   - **Furniture:** `$741,718.42` ventas | `$18,463.33` ganancia (`6.45%` del total, margen `2.49%`; `33.63%` de líneas en pérdida).
     - `Tables` acumula **`-$17,725.48`** (`-8.56%` margen, `26.1%` desc. prom., `203/319` líneas en pérdida).
     - `Bookcases` acumula **`-$3,472.56`** (`-3.02%` margen, `21.1%` desc. prom.).
     - **Efecto descuento dentro de Furniture:** Con `Discount ≤ 20%` (`1,579` líneas, `$546,849.05` ventas), `Furniture` gana **`+$72,929.03`** (**`+13.34%` margen**). Con `Discount > 20%` (`541` líneas, `$194,869.37` ventas), pierde **`-$54,465.70`** (**`-27.95%` margen**).

4. **Interpretación empresarial:**
   `Furniture` tiene una economía unitaria saludable cuando se vende cerca del precio de lista (`13.34%`), pero su menor colchón de margen no soporta rebajas del `25%–50%` en `Tables` y `Bookcases`. En la región `Central`, toda la categoría `Furniture` opera con pérdida neta (`-$2,871.05`, `-1.75%`).

5. **Recomendación de negocio:**
   - Revisar precios de lista y condiciones con proveedores en **Tables** y **Bookcases**, y fijar un **tope específico de descuento del 15%** para `Furniture`.
   - Reorientar presupuesto comercial hacia líneas de alto margen (`Copiers`, `Accessories`, `Paper`, `Appliances`).

---

## Hallazgo 3: 306 productos deficitarios drenan $77.1K, incluidos artículos Top 10 en ventas

1. **Descripción del hallazgo:**
   El `16.2%` del catálogo (`306` de `1,894` SKUs únicos) acumula pérdidas netas por **`-$77,092.02`**. Críticamente, varios productos que figuran entre los **10 más vendidos** no generan utilidades o destruyen valor.

2. **Indicador que lo respalda:**
   - `Product Ranking`, `Total Sales`, `Total Profit`, `Profit Margin`, `Average Discount`

3. **Evidencia obtenida del dataset:**
   - **Producto estrella en ganancia:** *Canon imageCLASS 2200 Advanced Copier* — `$61,599.82` ventas, **`+$25,199.93` ganancia** (`40.91%` margen, `12%` desc. prom.).
   - **Mayores generadores de pérdida:**
     1. *Cubify CubeX 3D Printer Double Head Print* (`Machines`): `$11,099.96` ventas | **`-$8,879.97` pérdida** (`-80.0%` margen, `53.3%` desc. prom.).
     2. *Lexmark MX611dhe Monochrome Laser Printer* (`Machines`): `$16,829.90` ventas | **`-$4,589.97` pérdida** (`-27.3%` margen, `40.0%` desc. prom.).
     3. *Cubify CubeX 3D Printer Triple Head Print* (`Machines`): `$7,999.98` ventas | **`-$3,839.99` pérdida** (`-48.0%` margen, `50.0%` desc. prom.).
     4. *Chromcraft Bull-Nose Wood Oval Conference Tables* (`Tables`): `$9,917.64` ventas | **`-$2,876.12` pérdida** (`-29.0%` margen, `28.0%` desc. prom.).
   - **Trampas de alto volumen y baja/nula rentabilidad (dentro del Top 10 en ventas):**
     - `#3` en ventas: *Cisco TelePresence System EX90* (`$22,638.48` ventas | `-$1,811.08` ganancia con `50%` de descuento).
     - `#4` en ventas: *HON 5400 Series Task Chairs for Big and Tall* (`$21,870.58` ventas | `$0.00` ganancia neta con `20%` de descuento).
     - `#9` en ventas: *GBC DocuBind P400 Electric Binding System* (`$17,965.07` ventas | `-$1,878.17` ganancia con `45%` de descuento).

4. **Interpretación empresarial:**
   Evaluar el portafolio únicamente por facturación oculta fugas severas de margen. En `Machines` (`1.79%` de margen global), solo tres impresoras de alto ticket con descuentos del `40%–53%` destruyen más de `$17.3K` de ganancia.

5. **Recomendación de negocio:**
   - Someter los **306 SKUs deficitarios** a un plan de racionalización: renegociar costo con proveedor, excluir de promociones o descontinuar modelos crónicamente negativos en `Tables` y `3D Printers`.
   - Migrar los incentivos comerciales desde metas puras de facturación (`Total Sales`) hacia **metas ponderadas por margen / ganancia bruta**.

---

## Hallazgo 4: Fuerte polarización geográfica asociada a políticas regionales de descuento

1. **Descripción del hallazgo:**
   El desempeño territorial es altamente desigual: `West` y `East` producen el **69.81%** de las ganancias, mientras `Central` cae a un margen del **`7.92%`** pese a vender `$109.5K` más que `South`. A nivel estatal, **10 de las 49 jurisdicciones operan en pérdida neta**.

2. **Indicador que lo respalda:**
   - `Total Sales`, `Total Profit`, `Profit Margin` y `Average Discount` por `Region`, `State` y `City`

3. **Evidencia obtenida del dataset:**
   - **Resumen regional:**
     - `West`: `$725,457.82` ventas | `$108,418.45` ganancia (`14.94%` margen | `10.9%` desc. prom.)
     - `East`: `$678,499.87` ventas | `$91,534.84` ganancia (`13.49%` margen | `14.5%` desc. prom.)
     - `South`: `$391,721.91` ventas | `$46,749.43` ganancia (`11.93%` margen | `14.7%` desc. prom.)
     - `Central`: `$501,239.89` ventas | `$39,706.36` ganancia (**`7.92%` margen** | **`24.0%` desc. prom.**)
   - **Contraste estatal:**
     - Estados más rentables: `California` (`+$76,381.39`, `7.3%` desc.), `New York` (`+$74,038.55`, `5.5%` desc.), `Washington` (`+$33,402.65`, `6.4%` desc.), `Michigan` (`+$24,463.19`, `0.7%` desc.).
     - Estados con mayores pérdidas: `Texas` (**`-$25,729.36`**, `37.0%` desc.), `Ohio` (**`-$16,959.32`**, `32.5%` desc.), `Pennsylvania` (**`-$15,559.96`**, `32.9%` desc.) e `Illinois` (**`-$12,607.89`**, `39.0%` desc.). Los 10 estados en pérdida registran descuentos promedio entre `28.4%` y `39.0%`.
   - **Contraste en ciudades:** `Philadelphia` (`-$13,837.77`), `Houston` (`-$10,153.55`) y `Chicago` (`-$6,654.57`) están entre las 7 ciudades con mayor facturación pero lideran las pérdidas (`33%–38%` desc. prom.), frente a `New York City` (`+$62,036.98`, `24.2%` margen) y `Seattle` (`+$29,156.10`, `24.4%` margen) con apenas `6%` de descuento promedio.

4. **Interpretación empresarial:**
   Existe una brecha evidente de gobernanza de precios entre territorios: mercados de alta demanda como `Texas`, `Illinois`, `Ohio` y `Pennsylvania` aplican descuentos localizados agresivos (`32%–39%` promedio) que los convierten en centros de pérdida.

5. **Recomendación de negocio:**
   - Estandarizar la política comercial de descuentos en **Texas, Ohio, Pennsylvania e Illinois**, alineando sus techos promocionales con los de `West` y `New York` (`≤15%–20%`).
   - Implementar revisiones trimestrales por territorio usando la página de Drillthrough `Regional Detail`, vigilando `Loss-Making Lines %` junto con las ventas.

---

## Hallazgo 5: Cartera de clientes diversificada pero con 19.5% de cuentas deficitarias

1. **Descripción del hallazgo:**
   Las ventas están bien diversificadas entre `793` clientes (el Top 10 representa solo el `6.70%` de los ingresos), lo que reduce el riesgo de concentración. No obstante, **155 clientes (`19.5%`) generan pérdida neta**, incluido el **cliente #1 en facturación**.

2. **Indicador que lo respalda:**
   - `Sales by Segment`, `Average Order Value`, `Customer Ranking`, `Total Profit`, `Profit Margin`

3. **Evidencia obtenida del dataset:**
   - **Segmentos:**
     - `Consumer`: `50.56%` de ventas (`$1,161,401.34`), `2,586` pedidos, `11.55%` margen, `$449.11` AOV.
     - `Corporate`: `30.74%` de ventas (`$706,146.37`), `1,514` pedidos, `13.03%` margen, `$466.41` AOV.
     - `Home Office`: `18.69%` de ventas (`$429,371.78`), `909` pedidos, **mayor margen (`14.05%`)** y **mayor ticket promedio (`$472.36`)**, con el menor descuento promedio (`14.70%`).
   - **Paradoja en clientes clave:**
     - `#1` en ventas: **Sean Miller** (`Home Office`) — `$25,043.05` en 5 pedidos, pero **`-$1,980.74` de pérdida neta** (`-7.91%` margen), arrastrado por un pedido de `$22,638.48` con `50%` de descuento.
     - `#2` en ventas / `#1` en ganancia: **Tamara Chand** (`Corporate`) — `$19,052.22` ventas, **`+$8,981.32` ganancia** (`47.14%` margen, `11.7%` desc. prom.).
     - `#3` en ventas / `#2` en ganancia: **Raymond Buch** (`Consumer`) — `$15,117.34` ventas, **`+$6,976.10` ganancia** (`46.15%` margen).

4. **Interpretación empresarial:**
   `Home Office` y `Corporate` presentan mejor rentabilidad unitaria y mayor ticket promedio que `Consumer`. A nivel individual, la falta de control sobre descuentos especiales permite que cuentas de alto volumen terminen destruyendo margen.

5. **Recomendación de negocio:**
   - Impulsar campañas de captación y fidelización en los segmentos **`Home Office`** y **`Corporate`** para mejorar la mezcla de rentabilidad.
   - Incorporar **monitoreo de rentabilidad por cuenta** (mediante el Drillthrough `Customer Detail`) antes de aprobar cotizaciones especiales a clientes de alto gasto.

---

## Hallazgo 6: Sólida expansión multianual con marcada estacionalidad en Q4

1. **Descripción del hallazgo:**
   Tras una ligera contracción en 2015 (`-2.78%` YoY en ventas, pero `+24.34%` en ganancias), la compañía aceleró en 2016 (`+29.47%`) y 2017 (`+20.36%`), logrando un crecimiento acumulado de `+51.50%` en ventas y `+88.55%` en ganancias. La demanda muestra un patrón estacional muy marcado en **septiembre y el cuarto trimestre (Q4)**.

2. **Indicador que lo respalda:**
   - `Sales YoY %`, `Profit YoY %`, `Monthly Sales Growth`, `Total Sales` por `Quarter` y `Month`

3. **Evidencia obtenida del dataset:**
   - **Evolución anual:** `2014`: `$483.97K` (`10.24%` margen) → `2015`: `$470.53K` (`13.10%`) → `2016`: `$609.21K` (`13.43%`) → `2017`: `$733.22K` (`12.74%`).
   - **Participación trimestral:** `Q1`: `15.66%` | `Q2`: `19.38%` | `Q3`: `26.73%` | **`Q4`: `38.23%`** (`$878,077.56` ventas, `$110,621.66` ganancia).
   - **Meses pico vs. valle:**
     - Picos: **Noviembre** (`$352,461.07` | `15.34%`), **Diciembre** (`$325,293.50` | `14.16%`) y **Septiembre** (`$307,649.95` | `13.39%`). En conjunto concentran el **`42.90%`** de las ventas anuales; sin embargo, noviembre muestra una compresión de margen al `10.06%`.
     - Valle: **Febrero** (`$59,751.25` | `2.60%` de ventas), pero registra el **margen mensual más alto (`17.23%`)**.

4. **Interpretación empresarial:**
   Casi el `43%` de la facturación anual se concentra en solo tres meses (`sep`, `nov`, `dic`), en línea con el retorno corporativo/escolar de septiembre y las compras de cierre de año/festividades en Q4. La caída de margen en noviembre sugiere sobre-descuento promocional en momentos en que la demanda orgánica ya está en máximos.

5. **Recomendación de negocio:**
   - Planificar abastecimiento y capacidad logística antes de **septiembre y Q4** (considerando el plazo promedio de `5.0` días en `Standard Class`).
   - **Evitar descuentos agresivos (`>20%`) en noviembre**, donde la demanda orgánica ya garantiza volumen pico, y concentrar promociones controladas (`10%–15%`) en los meses valle (**enero–febrero**) para suavizar la curva operativa sin erosionar márgenes.
