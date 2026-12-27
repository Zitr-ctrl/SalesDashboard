param(
    [string]$PayloadPath,
    [string]$OutDir
)

Add-Type -AssemblyName System.Drawing
[System.Threading.Thread]::CurrentThread.CurrentCulture = [System.Globalization.CultureInfo]::GetCultureInfo("en-US")
[System.Threading.Thread]::CurrentThread.CurrentUICulture = [System.Globalization.CultureInfo]::GetCultureInfo("en-US")

$data = Get-Content -Raw -Encoding UTF8 $PayloadPath | ConvertFrom-Json

# Color helpers
function HexColor([string]$hex, [int]$alpha = 255) {
    $h = $hex.TrimStart('#')
    $r = [Convert]::ToInt32($h.Substring(0,2), 16)
    $g = [Convert]::ToInt32($h.Substring(2,2), 16)
    $b = [Convert]::ToInt32($h.Substring(4,2), 16)
    return [System.Drawing.Color]::FromArgb($alpha, $r, $g, $b)
}

function MarginColor([double]$m) {
    if ($m -lt 0) { return HexColor "#C0392B" }
    if ($m -lt 10) { return HexColor "#D97706" }
    return HexColor "#1E8449"
}

function FmtK([double]$v) {
    $a = [Math]::Abs($v)
    $sign = if ($v -lt 0) { "-" } else { "" }
    if ($a -ge 1000000) { return ($sign + '$' + ('{0:N2}M' -f ($a / 1000000.0))) }
    if ($a -ge 1000)    { return ($sign + '$' + ('{0:N1}K' -f ($a / 1000.0))) }
    return ($sign + '$' + ('{0:N0}' -f $a))
}

function Trunc([string]$s, [int]$n) {
    if ($s.Length -le $n) { return $s }
    return $s.Substring(0, $n - 3) + "..."
}

$NAVY   = HexColor "#0F2942"
$STEEL  = HexColor "#1F5A8A"
$TEAL   = HexColor "#0D9488"
$GREEN  = HexColor "#1E8449"
$AMBER  = HexColor "#D97706"
$RED    = HexColor "#C0392B"
$SLATE  = HexColor "#64748B"
$DARK   = HexColor "#0F172A"
$BG     = HexColor "#F1F5F9"
$BORDER = HexColor "#CBD5E1"
$LIGHT  = HexColor "#E2E8F0"
$WHITE  = [System.Drawing.Color]::White

function New-Canvas {
    $bmp = New-Object System.Drawing.Bitmap(1280, 720)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $g.Clear($BG)
    return @{ bmp = $bmp; g = $g }
}

function Draw-Card($g, [int]$x, [int]$y, [int]$w, [int]$h, [string]$title, [string]$sub = "", $accent = $null) {
    $shadowBrush = New-Object System.Drawing.SolidBrush((HexColor "#0F172A" 14))
    $g.FillRectangle($shadowBrush, $x + 1, $y + 2, $w, $h)
    $shadowBrush.Dispose()

    $bgBrush = New-Object System.Drawing.SolidBrush($WHITE)
    $g.FillRectangle($bgBrush, $x, $y, $w, $h)
    $bgBrush.Dispose()

    $pen = New-Object System.Drawing.Pen($LIGHT, 1)
    $g.DrawRectangle($pen, $x, $y, $w, $h)
    $pen.Dispose()

    if ($null -ne $accent) {
        $ab = New-Object System.Drawing.SolidBrush($accent)
        $g.FillRectangle($ab, $x, $y, $w, 4)
        $ab.Dispose()
    }

    if ($title -ne "") {
        $ft = New-Object System.Drawing.Font("Segoe UI", 10.5, [System.Drawing.FontStyle]::Bold)
        $bt = New-Object System.Drawing.SolidBrush($NAVY)
        $g.DrawString($title, $ft, $bt, $x + 12, $y + 10)
        $ft.Dispose(); $bt.Dispose()
    }
    if ($sub -ne "") {
        $fs = New-Object System.Drawing.Font("Segoe UI", 8.2)
        $bs = New-Object System.Drawing.SolidBrush($SLATE)
        $sf = New-Object System.Drawing.StringFormat
        $sf.Alignment = [System.Drawing.StringAlignment]::Far
        $g.DrawString($sub, $fs, $bs, $x + $w - 12, $y + 12, $sf)
        $fs.Dispose(); $bs.Dispose(); $sf.Dispose()
    }
}

function Draw-Header($g, [string]$title, [string]$subtitle, [int]$activeTab, [string[]]$slicers, [string]$rightNote) {
    $nb = New-Object System.Drawing.SolidBrush($NAVY)
    $g.FillRectangle($nb, 0, 0, 1280, 56)
    $nb.Dispose()

    $f1 = New-Object System.Drawing.Font("Segoe UI", 13.5, [System.Drawing.FontStyle]::Bold)
    $f2 = New-Object System.Drawing.Font("Segoe UI", 8.5)
    $wb = New-Object System.Drawing.SolidBrush($WHITE)
    $sb = New-Object System.Drawing.SolidBrush((HexColor "#94A3B8"))
    $g.DrawString($title, $f1, $wb, 18, 9)
    $g.DrawString($subtitle, $f2, $sb, 18, 33)
    $f1.Dispose(); $f2.Dispose(); $sb.Dispose()

    # Nav pills
    $tabs = @("1. Executive Overview", "2. Product Performance", "3. Customer & Regional")
    $fn = New-Object System.Drawing.Font("Segoe UI", 8.5, [System.Drawing.FontStyle]::Bold)
    $tx = 755
    for ($i = 0; $i -lt 3; $i++) {
        $tw = 165
        $bgc = if ($i -eq $activeTab) { $TEAL } else { HexColor "#FFFFFF" 24 }
        $pb = New-Object System.Drawing.SolidBrush($bgc)
        $g.FillRectangle($pb, $tx, 14, $tw, 28)
        $pb.Dispose()
        $sf = New-Object System.Drawing.StringFormat
        $sf.Alignment = [System.Drawing.StringAlignment]::Center
        $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
        $rect = New-Object System.Drawing.RectangleF($tx, 14, $tw, 28)
        $g.DrawString($tabs[$i], $fn, $wb, $rect, $sf)
        $sf.Dispose()
        $tx += $tw + 8
    }
    $fn.Dispose(); $wb.Dispose()

    # Slicer bar
    $wbg = New-Object System.Drawing.SolidBrush($WHITE)
    $g.FillRectangle($wbg, 0, 56, 1280, 34)
    $wbg.Dispose()
    $lpen = New-Object System.Drawing.Pen($LIGHT, 1)
    $g.DrawLine($lpen, 0, 90, 1280, 90)
    $lpen.Dispose()

    $sx = 18
    $fs = New-Object System.Drawing.Font("Segoe UI", 8.5)
    $fb = New-Object System.Drawing.SolidBrush($DARK)
    $sbg = New-Object System.Drawing.SolidBrush((HexColor "#F8FAFC"))
    $spen = New-Object System.Drawing.Pen($BORDER, 1)
    foreach ($sl in $slicers) {
        $sz = $g.MeasureString($sl, $fs)
        $sw = [int]$sz.Width + 18
        $g.FillRectangle($sbg, $sx, 62, $sw, 22)
        $g.DrawRectangle($spen, $sx, 62, $sw, 22)
        $g.DrawString($sl, $fs, $fb, $sx + 8, 65)
        $sx += $sw + 10
    }
    $rn = New-Object System.Drawing.Font("Segoe UI", 8.2, [System.Drawing.FontStyle]::Italic)
    $rnb = New-Object System.Drawing.SolidBrush($SLATE)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Far
    $g.DrawString($rightNote, $rn, $rnb, 1262, 66, $sf)
    $fs.Dispose(); $fb.Dispose(); $sbg.Dispose(); $spen.Dispose(); $rn.Dispose(); $rnb.Dispose(); $sf.Dispose()
}

function Draw-KPI($g, [int]$x, [int]$y, [int]$w, [int]$h, [string]$label, [string]$val, [string]$sub, $accent, $subColor) {
    Draw-Card $g $x $y $w $h "" "" $accent
    $fl = New-Object System.Drawing.Font("Segoe UI", 8, [System.Drawing.FontStyle]::Bold)
    $fv = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold)
    $fs = New-Object System.Drawing.Font("Segoe UI", 8.5, [System.Drawing.FontStyle]::Bold)
    $bl = New-Object System.Drawing.SolidBrush($SLATE)
    $bv = New-Object System.Drawing.SolidBrush($NAVY)
    $bs = New-Object System.Drawing.SolidBrush($subColor)
    $g.DrawString($label.ToUpper(), $fl, $bl, $x + 12, $y + 11)
    $g.DrawString($val, $fv, $bv, $x + 11, $y + 27)
    $g.DrawString($sub, $fs, $bs, $x + 12, $y + 60)
    $fl.Dispose(); $fv.Dispose(); $fs.Dispose(); $bl.Dispose(); $bv.Dispose(); $bs.Dispose()
}

# =============================================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =============================================================================
$c1 = New-Canvas; $g = $c1.g
Draw-Header $g "RETAIL SALES PERFORMANCE ANALYSIS" "Executive Commercial Dashboard  |  U.S. Operations (2014-2017)" 0 @("Year: All (2014-2017)", "Region: All (4)", "Category: All (3)", "Segment: All (3)") "Validated Star Schema Preview  |  9,993 Line Items"

$kw = 240; $kh = 82; $ky = 102
Draw-KPI $g 16   $ky $kw $kh "Total Sales"     (FmtK $data.kpis.sales)  '2017 YoY: +20.4% ($733.2K)' $NAVY  $GREEN
Draw-KPI $g 268  $ky $kw $kh "Total Profit"    (FmtK $data.kpis.profit) '2017 YoY: +14.2% ($93.4K)'  $GREEN $GREEN
Draw-KPI $g 520  $ky $kw $kh "Profit Margin"   ("$($data.kpis.margin)%") "0% Disc Margin: 29.5%"     $TEAL  $TEAL
Draw-KPI $g 772  $ky $kw $kh "Total Orders"    ('{0:N0}' -f $data.kpis.orders) ('AOV: $' + ('{0:N2}' -f $data.kpis.aov)) $STEEL $DARK
Draw-KPI $g 1024 $ky $kw $kh "Total Customers" ('{0:N0}' -f $data.kpis.customers) ("Avg Discount: $($data.kpis.avg_disc)%") $AMBER $AMBER

# Row 1 Left: Monthly Sales Line Chart
Draw-Card $g 16 196 792 256 "Monthly Sales Evolution & Q4 Seasonality" 'Q4 captures 38.2% of annual revenue (Nov peak: $352.5K)'
$px = 68; $py = 236; $pw = 724; $ph = 186
$maxS = 128000.0
$gridPen = New-Object System.Drawing.Pen($LIGHT, 1)
$axisFont = New-Object System.Drawing.Font("Segoe UI", 8)
$axisBrush = New-Object System.Drawing.SolidBrush($SLATE)
$sfR = New-Object System.Drawing.StringFormat; $sfR.Alignment = [System.Drawing.StringAlignment]::Far
foreach ($tick in @(0, 40000, 80000, 120000)) {
    $yy = [int]($py + $ph - ($tick / $maxS) * $ph)
    $g.DrawLine($gridPen, $px, $yy, $px + $pw, $yy)
    $g.DrawString("`$$($tick/1000)K", $axisFont, $axisBrush, $px - 6, $yy - 6, $sfR)
}

$pts = New-Object System.Collections.Generic.List[System.Drawing.PointF]
$nM = $data.monthly.Count
$avgS = ($data.monthly | Measure-Object -Property sales -Average).Average
for ($i = 0; $i -lt $nM; $i++) {
    $m = $data.monthly[$i]
    $xx = [float]($px + $i * ($pw / ($nM - 1.0)))
    $yy = [float]($py + $ph - ($m.sales / $maxS) * $ph)
    $pts.Add((New-Object System.Drawing.PointF($xx, $yy)))
    if ($m.ym.EndsWith("-01") -or $m.ym.EndsWith("-07")) {
        $g.DrawString($m.ym, $axisFont, $axisBrush, $xx - 18, $py + $ph + 6)
    }
}
# Area fill
$poly = New-Object System.Collections.Generic.List[System.Drawing.PointF]
$poly.Add((New-Object System.Drawing.PointF([float]$px, [float]($py + $ph))))
foreach ($p in $pts) { $poly.Add($p) }
$poly.Add((New-Object System.Drawing.PointF([float]($px + $pw), [float]($py + $ph))))
$areaBrush = New-Object System.Drawing.SolidBrush((HexColor "#1F5A8A" 30))
$g.FillPolygon($areaBrush, $poly.ToArray())
$areaBrush.Dispose()

# Avg dashed line
$yAvg = [float]($py + $ph - ($avgS / $maxS) * $ph)
$avgPen = New-Object System.Drawing.Pen($AMBER, 1.5); $avgPen.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$g.DrawLine($avgPen, $px, $yAvg, $px + $pw, $yAvg)
$ab = New-Object System.Drawing.SolidBrush($AMBER)
$g.DrawString(('Avg: $' + ('{0:N1}K/mo' -f ($avgS/1000))), $axisFont, $ab, $px + $pw - 4, $yAvg - 15, $sfR)
$avgPen.Dispose(); $ab.Dispose()

# Line & Q4 peak markers
$linePen = New-Object System.Drawing.Pen($NAVY, 2.4)
$g.DrawLines($linePen, $pts.ToArray())
$linePen.Dispose()
$dotB = New-Object System.Drawing.SolidBrush($TEAL)
for ($i = 0; $i -lt $nM; $i++) {
    if ($data.monthly[$i].sales -gt 75000) {
        $p = $pts[$i]
        $g.FillEllipse($dotB, $p.X - 4, $p.Y - 4, 8, 8)
    }
}
$dotB.Dispose()

# Row 1 Right: Sales & Margin by Region
Draw-Card $g 820 196 444 256 "Sales & Margin by Region" "Central lags at 7.9% margin"
$ry = 240; $maxReg = ($data.regions | Measure-Object -Property sales -Maximum).Maximum
$fB = New-Object System.Drawing.Font("Segoe UI", 9, [System.Drawing.FontStyle]::Bold)
$fR = New-Object System.Drawing.Font("Segoe UI", 8.5)
$bDark = New-Object System.Drawing.SolidBrush($DARK)
$bTrack = New-Object System.Drawing.SolidBrush($BG)
foreach ($r in $data.regions) {
    $g.DrawString($r.name, $fB, $bDark, 834, $ry)
    $mc = MarginColor $r.margin
    $mb = New-Object System.Drawing.SolidBrush($mc)
    $g.DrawString(("{0}  |  {1:N1}% margin ({2:N0}% disc)" -f (FmtK $r.sales), $r.margin, $r.disc), $fR, $mb, 1250, $ry, $sfR)
    $mb.Dispose()
    $g.FillRectangle($bTrack, 834, $ry + 20, 416, 20)
    $bw = [int](($r.sales / $maxReg) * 416)
    $bc = if ($r.margin -lt 10) { $AMBER } else { $STEEL }
    $barB = New-Object System.Drawing.SolidBrush($bc)
    $g.FillRectangle($barB, 834, $ry + 20, $bw, 20)
    $barB.Dispose()
    $ry += 52
}

# Row 2 Left: Sales vs Profit by Category
Draw-Card $g 16 464 686 242 "Sales vs. Profit by Category" "Navy: Sales  |  Colored: Profit (Furniture = 2.5%)"
$cy = 508; $maxCat = ($data.categories | Measure-Object -Property sales -Maximum).Maximum
foreach ($c in $data.categories) {
    $g.DrawString($c.name, $fB, $bDark, 30, $cy)
    $mc = MarginColor $c.margin
    $mb = New-Object System.Drawing.SolidBrush($mc)
    $g.DrawString(("Sales: {0}  |  Profit: {1} ({2:N1}%)" -f (FmtK $c.sales), (FmtK $c.profit), $c.margin), $fR, $mb, 688, $cy, $sfR)
    $mb.Dispose()
    $g.FillRectangle($bTrack, 30, $cy + 20, 658, 16)
    $ws = [int](($c.sales / $maxCat) * 658)
    $nb = New-Object System.Drawing.SolidBrush($NAVY)
    $g.FillRectangle($nb, 30, $cy + 20, $ws, 16); $nb.Dispose()
    $g.FillRectangle($bTrack, 30, $cy + 39, 658, 12)
    $wp = [Math]::Max(8, [int](($c.profit / $maxCat) * 658))
    $pb = New-Object System.Drawing.SolidBrush($mc)
    $g.FillRectangle($pb, 30, $cy + 39, $wp, 12); $pb.Dispose()
    $cy += 64
}

# Row 2 Right: Segment Donut Chart
Draw-Card $g 714 464 550 242 "Sales Distribution by Customer Segment" "Home Office leads margin (14.0%)"
$dx = 746; $dy = 516; $dd = 160
$segCols = @($NAVY, $STEEL, $TEAL)
$startAng = -90.0
for ($i = 0; $i -lt $data.segments.Count; $i++) {
    $s = $data.segments[$i]
    $sweep = [float]($s.share * 3.6)
    $sb = New-Object System.Drawing.SolidBrush($segCols[$i])
    $g.FillPie($sb, $dx, $dy, $dd, $dd, $startAng, $sweep)
    $sb.Dispose()
    $startAng += $sweep
}
$holeB = New-Object System.Drawing.SolidBrush($WHITE)
$g.FillEllipse($holeB, $dx + 38, $dy + 38, $dd - 76, $dd - 76)
$holeB.Dispose()
$sfC = New-Object System.Drawing.StringFormat; $sfC.Alignment = [System.Drawing.StringAlignment]::Center
$fMid = New-Object System.Drawing.Font("Segoe UI", 12, [System.Drawing.FontStyle]::Bold)
$bNavy = New-Object System.Drawing.SolidBrush($NAVY)
$g.DrawString((FmtK $data.kpis.sales), $fMid, $bNavy, $dx + $dd/2, $dy + 65, $sfC)
$g.DrawString("Total Sales", $axisFont, $axisBrush, $dx + $dd/2, $dy + 86, $sfC)

$ly = 528
for ($i = 0; $i -lt $data.segments.Count; $i++) {
    $s = $data.segments[$i]
    $swb = New-Object System.Drawing.SolidBrush($segCols[$i])
    $g.FillRectangle($swb, 944, $ly + 3, 12, 12); $swb.Dispose()
    $g.DrawString($s.name, $fB, $bDark, 964, $ly)
    $g.DrawString(("{0} ({1:N1}%)" -f (FmtK $s.sales), $s.share), $fB, $bNavy, 1246, $ly, $sfR)
    $g.DrawString(("{0:N0} orders  |  Margin: {1:N1}%" -f $s.orders, $s.margin), $axisFont, $axisBrush, 964, $ly + 17)
    $ly += 48
}

$c1.bmp.Save((Join-Path $OutDir "executive_overview.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c1.bmp.Dispose()

# =============================================================================
# PAGE 2: PRODUCT PERFORMANCE
# =============================================================================
$c2 = New-Canvas; $g = $c2.g
Draw-Header $g "PRODUCT PERFORMANCE & PROFITABILITY DIAGNOSTICS" "SKU Margin Leakage, Sub-Category Extremes & Discount Sensitivity (r = -0.8645)" 1 @("Year: All (2014-2017)", "Category: All (3)", "Sub-Category: All (17)", "Loss SKUs: 306 / 1,894 (16.2%)") 'Cumulative Loss from Unprofitable SKUs: -$77.1K'

function Draw-ProdBars($g, [int]$x, [int]$y, [int]$w, [int]$h, [string]$title, [string]$sub, $items, [string]$mode) {
    Draw-Card $g $x $y $w $h $title $sub
    $maxV = 1.0
    foreach ($it in $items) {
        $v = if ($mode -eq "sales") { $it.sales } else { [Math]::Abs($it.profit) }
        if ($v -gt $maxV) { $maxV = $v }
    }
    $cy = $y + 38
    $fn = New-Object System.Drawing.Font("Segoe UI", 8.0)
    $fb = New-Object System.Drawing.Font("Segoe UI", 8.0, [System.Drawing.FontStyle]::Bold)
    $bD = New-Object System.Drawing.SolidBrush($DARK)
    $bT = New-Object System.Drawing.SolidBrush($BG)
    $sfR = New-Object System.Drawing.StringFormat; $sfR.Alignment = [System.Drawing.StringAlignment]::Far
    foreach ($it in $items) {
        $lbl = Trunc $it.name 34
        $g.DrawString($lbl, $fn, $bD, $x + 12, $cy)
        if ($mode -eq "sales") {
            $col = MarginColor $it.margin
            $valTxt = "{0} ({1:N0}%)" -f (FmtK $it.sales), $it.margin
            $ratio = $it.sales / $maxV
        } elseif ($mode -eq "profit") {
            $col = $GREEN
            $valTxt = FmtK $it.profit
            $ratio = $it.profit / $maxV
        } else {
            $col = $RED
            $valTxt = "{0} ({1:N0}% d)" -f (FmtK $it.profit), $it.disc
            $ratio = [Math]::Abs($it.profit) / $maxV
        }
        $cb = New-Object System.Drawing.SolidBrush($col)
        $g.DrawString($valTxt, $fb, $cb, $x + $w - 12, $cy, $sfR)
        $g.FillRectangle($bT, $x + 12, $cy + 15, $w - 24, 9)
        $g.FillRectangle($cb, $x + 12, $cy + 15, [Math]::Max(6, [int]($ratio * ($w - 24))), 9)
        $cb.Dispose()
        $cy += 31
    }
    $fn.Dispose(); $fb.Dispose(); $bD.Dispose(); $bT.Dispose(); $sfR.Dispose()
}

Draw-ProdBars $g 16  102 408 294 "Top 8 Products by Sales"       "Color = Margin Status"        $data.top_sales_prods  "sales"
Draw-ProdBars $g 436 102 408 294 "Top 8 Products by Profit"      "Led by Copiers & Binders"     $data.top_profit_prods "profit"
Draw-ProdBars $g 856 102 408 294 "Top 8 Loss-Making Products"    "Heavy discounting drain"      $data.bot_profit_prods "loss"

# Bottom Left: Sub-Category Extremes Table (Top 5 + Bottom 5)
Draw-Card $g 16 408 626 298 "Sub-Category Profitability Extremes" "Top 5 Profitable & Bottom 5 Sub-Categories"
$subShow = @()
$subShow += $data.subcats[0..4]
$subShow += $data.subcats[($data.subcats.Count - 5)..($data.subcats.Count - 1)]

$ty = 442
$hBrush = New-Object System.Drawing.SolidBrush((HexColor "#F8FAFC"))
$g.FillRectangle($hBrush, 26, $ty, 606, 22); $hBrush.Dispose()
$fTh = New-Object System.Drawing.Font("Segoe UI", 8.2, [System.Drawing.FontStyle]::Bold)
$fTd = New-Object System.Drawing.Font("Segoe UI", 8.2)
$bDark2 = New-Object System.Drawing.SolidBrush($DARK)
$bSl2 = New-Object System.Drawing.SolidBrush($SLATE)
$sfR2 = New-Object System.Drawing.StringFormat; $sfR2.Alignment = [System.Drawing.StringAlignment]::Far
$g.DrawString("Sub-Category", $fTh, $bDark2, 32, $ty + 4)
$g.DrawString("Category",     $fTh, $bDark2, 165, $ty + 4)
$g.DrawString("Sales",        $fTh, $bDark2, 375, $ty + 4, $sfR2)
$g.DrawString("Profit",       $fTh, $bDark2, 470, $ty + 4, $sfR2)
$g.DrawString("Margin",       $fTh, $bDark2, 550, $ty + 4, $sfR2)
$g.DrawString("Avg Disc",     $fTh, $bDark2, 624, $ty + 4, $sfR2)

$ty += 25
$rPen = New-Object System.Drawing.Pen($LIGHT, 1)
foreach ($sc in $subShow) {
    $mc = MarginColor $sc.margin
    $mb = New-Object System.Drawing.SolidBrush($mc)
    $g.DrawString($sc.sub, $fTh, $bDark2, 32, $ty + 2)
    $g.DrawString($sc.cat, $fTd, $bSl2, 165, $ty + 2)
    $g.DrawString((FmtK $sc.sales),  $fTd, $bDark2, 375, $ty + 2, $sfR2)
    $g.DrawString((FmtK $sc.profit), $fTh, $mb,     470, $ty + 2, $sfR2)
    $g.DrawString(("{0:N1}%" -f $sc.margin), $fTh, $mb, 550, $ty + 2, $sfR2)
    $g.DrawString(("{0:N1}%" -f $sc.disc),   $fTd, $bSl2, 624, $ty + 2, $sfR2)
    $mb.Dispose()
    $g.DrawLine($rPen, 26, $ty + 21, 632, $ty + 21)
    $ty += 23
}

# Bottom Right: Scatter Plot (Avg Discount vs Profit Margin by Sub-Category, bubble = Sales)
Draw-Card $g 654 408 610 298 "Discount vs. Profit Margin by Sub-Category" "Bubble = Sales | Navy=Tech, Teal=Office, Amber=Furn"
$sx0 = 708; $sy0 = 446; $sw0 = 536; $sh0 = 222
function MapX([double]$d) { return [float]($sx0 + ($d / 42.0) * $sw0) }
function MapY([double]$m) { return [float]($sy0 + $sh0 - (($m - (-15.0)) / 65.0) * $sh0) }

# Danger zone (>20% discount & <0% margin)
$x20 = MapX 20.0; $y0 = MapY 0.0
$lossZone = New-Object System.Drawing.SolidBrush((HexColor "#C0392B" 20))
$g.FillRectangle($lossZone, $x20, $y0, ($sx0 + $sw0 - $x20), ($sy0 + $sh0 - $y0))
$lossZone.Dispose()

$gPen = New-Object System.Drawing.Pen($LIGHT, 1)
foreach ($yt in @(-10, 0, 15, 30, 45)) {
    $yy = MapY $yt
    $g.DrawLine($gPen, $sx0, $yy, $sx0 + $sw0, $yy)
    $g.DrawString("$yt%", $fTd, $bSl2, $sx0 - 6, $yy - 6, $sfR2)
}
foreach ($xt in @(0, 10, 20, 30, 40)) {
    $xx = MapX $xt
    $g.DrawLine($gPen, $xx, $sy0, $xx, $sy0 + $sh0)
    $g.DrawString("$xt%", $fTd, $bSl2, $xx - 10, $sy0 + $sh0 + 5)
}
$g.DrawString("Average Discount (%)", $fTh, $bSl2, $sx0 + $sw0/2 - 55, $sy0 + $sh0 + 20)

$dashR = New-Object System.Drawing.Pen($RED, 1.4); $dashR.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$dashA = New-Object System.Drawing.Pen($AMBER, 1.4); $dashA.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$g.DrawLine($dashR, $sx0, $y0, $sx0 + $sw0, $y0)
$g.DrawLine($dashA, $x20, $sy0, $x20, $sy0 + $sh0)
$bAm = New-Object System.Drawing.SolidBrush($AMBER)
$bRd = New-Object System.Drawing.SolidBrush($RED)
$g.DrawString("20% Discount Threshold", $fTh, $bAm, $x20 + 5, $sy0 + 4)
$g.DrawString('LOSS ZONE (>20% Disc = -$135.4K)', $fTh, $bRd, $sx0 + $sw0 - 4, $sy0 + $sh0 - 18, $sfR2)
$dashR.Dispose(); $dashA.Dispose(); $bAm.Dispose(); $bRd.Dispose()

$maxSubS = ($data.subcats | Measure-Object -Property sales -Maximum).Maximum
$lblSet = @("Tables", "Bookcases", "Binders", "Copiers", "Phones", "Machines", "Chairs", "Paper", "Supplies")
$wPen = New-Object System.Drawing.Pen($WHITE, 1.2)
foreach ($sc in $data.subcats) {
    $cx = MapX $sc.disc; $cy = MapY $sc.margin
    $rad = [float](6 + ($sc.sales / $maxSubS) * 14)
    $cc = if ($sc.cat -eq "Technology") { HexColor "#0F2942" 190 } elseif ($sc.cat -eq "Office Supplies") { HexColor "#0D9488" 190 } else { HexColor "#D97706" 190 }
    $bb = New-Object System.Drawing.SolidBrush($cc)
    $g.FillEllipse($bb, $cx - $rad, $cy - $rad, $rad * 2, $rad * 2)
    $g.DrawEllipse($wPen, $cx - $rad, $cy - $rad, $rad * 2, $rad * 2)
    $bb.Dispose()
    if ($lblSet -contains $sc.sub) {
        $dy = if ($sc.sub -in @("Bookcases", "Supplies", "Machines", "Chairs")) { $rad + 2 } else { -$rad - 13 }
        $g.DrawString($sc.sub, $fTh, $bDark2, $cx - 18, $cy + $dy)
    }
}
$wPen.Dispose(); $rPen.Dispose(); $gPen.Dispose()

$c2.bmp.Save((Join-Path $OutDir "product_performance.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c2.bmp.Dispose()

# =============================================================================
# PAGE 3: CUSTOMER & REGIONAL ANALYSIS
# =============================================================================
$c3 = New-Canvas; $g = $c3.g
Draw-Header $g "CUSTOMER & REGIONAL PERFORMANCE ANALYSIS" "Territory Profitability, City Concentration, Customer Segments & Drillthrough Insights" 2 @("Year: All (2014-2017)", "Region: All (4)", "Segment: All (3)", "Loss States: 10 / 49 Jurisdictions") "Drillthrough Enabled: Customer Detail & Regional Detail"

$fTh = New-Object System.Drawing.Font("Segoe UI", 8.2, [System.Drawing.FontStyle]::Bold)
$fTd = New-Object System.Drawing.Font("Segoe UI", 8.2)
$bDark3 = New-Object System.Drawing.SolidBrush($DARK)
$bSl3 = New-Object System.Drawing.SolidBrush($SLATE)
$bTr3 = New-Object System.Drawing.SolidBrush($BG)
$sfR3 = New-Object System.Drawing.StringFormat; $sfR3.Alignment = [System.Drawing.StringAlignment]::Far
$sfC3 = New-Object System.Drawing.StringFormat; $sfC3.Alignment = [System.Drawing.StringAlignment]::Center

# Top Left: State Profit Polarization
Draw-Card $g 16 102 468 274 "State Profit Polarization" "Top 5 Profit vs. Bottom 5 Loss States (w/ Avg Disc)"
$maxSt = 76500.0
$sy = 136
$bGr3 = New-Object System.Drawing.SolidBrush($GREEN)
$bRd3 = New-Object System.Drawing.SolidBrush($RED)
$g.DrawString("TOP 5 PROFITABLE STATES", $fTh, $bGr3, 28, $sy); $sy += 17
foreach ($st in $data.top_states) {
    $g.DrawString($st.state, $fTd, $bDark3, 28, $sy)
    $g.FillRectangle($bTr3, 125, $sy + 2, 230, 12)
    $g.FillRectangle($bGr3, 125, $sy + 2, [Math]::Max(8, [int](($st.profit / $maxSt) * 230)), 12)
    $g.DrawString((FmtK $st.profit), $fTh, $bGr3, 428, $sy, $sfR3)
    $g.DrawString(("{0:N0}%" -f $st.disc), $fTd, $bSl3, 472, $sy, $sfR3)
    $sy += 20
}
$sy += 8
$g.DrawString("BOTTOM 5 LOSS-MAKING STATES", $fTh, $bRd3, 28, $sy); $sy += 17
foreach ($st in $data.bot_states) {
    $g.DrawString($st.state, $fTd, $bDark3, 28, $sy)
    $g.FillRectangle($bTr3, 125, $sy + 2, 230, 12)
    $g.FillRectangle($bRd3, 125, $sy + 2, [Math]::Max(8, [int](([Math]::Abs($st.profit) / $maxSt) * 230)), 12)
    $g.DrawString((FmtK $st.profit), $fTh, $bRd3, 428, $sy, $sfR3)
    $g.DrawString(("{0:N0}%" -f $st.disc), $fTd, $bSl3, 472, $sy, $sfR3)
    $sy += 20
}

# Top Center: Profit by Region (Columns)
Draw-Card $g 496 102 376 274 "Profit by Region" "West & East = 69.8% of total profit"
$regByP = $data.regions | Sort-Object -Property profit -Descending
$maxRP = ($regByP | Measure-Object -Property profit -Maximum).Maximum
$rx = 528; $baseY = 324
foreach ($r in $regByP) {
    $bh = [int](($r.profit / $maxRP) * 150)
    $col = if ($r.margin -lt 10) { $AMBER } else { $NAVY }
    $cb = New-Object System.Drawing.SolidBrush($col)
    $g.FillRectangle($cb, $rx, $baseY - $bh, 58, $bh)
    $g.DrawString((FmtK $r.profit), $fTh, $cb, $rx + 29, $baseY - $bh - 17, $sfC3)
    $g.DrawString($r.name, $fTh, $bDark3, $rx + 29, $baseY + 6, $sfC3)
    $g.DrawString(("{0:N1}% m" -f $r.margin), $fTd, $bSl3, $rx + 29, $baseY + 22, $sfC3)
    $cb.Dispose()
    $rx += 86
}

# Top Right: Orders & Revenue by Segment
Draw-Card $g 884 102 380 274 "Orders & Sales by Segment" "5,009 Unique Orders"
$maxOrd = ($data.segments | Measure-Object -Property orders -Maximum).Maximum
$oy = 148
$bTeal3 = New-Object System.Drawing.SolidBrush($TEAL)
foreach ($s in $data.segments) {
    $g.DrawString($s.name, $fTh, $bDark3, 898, $oy)
    $g.DrawString(("{0:N0} orders | {1} | {2:N1}%" -f $s.orders, (FmtK $s.sales), $s.margin), $fTd, $bDark3, 1250, $oy, $sfR3)
    $g.FillRectangle($bTr3, 898, $oy + 19, 352, 18)
    $g.FillRectangle($bTeal3, 898, $oy + 19, [int](($s.orders / $maxOrd) * 352), 18)
    $oy += 54
}
$g.DrawString("Concentration: Top 10 customers = 6.70% of sales.", $fTd, $bSl3, 898, 326)
$g.DrawString("Alert: 155 / 793 customers (19.5%) are net unprofitable.", $fTh, $bRd3, 898, 344)

# Bottom Left: Top 10 Customers Table
Draw-Card $g 16 388 730 318 "Top 10 Customers by Sales" "Alert: #1 Customer (Sean Miller) operates at -7.9% margin"
$ty = 420
$hb = New-Object System.Drawing.SolidBrush((HexColor "#F8FAFC"))
$g.FillRectangle($hb, 26, $ty, 710, 22)
$g.DrawString("Rank",          $fTh, $bDark3, 32,  $ty + 4)
$g.DrawString("Customer Name", $fTh, $bDark3, 76,  $ty + 4)
$g.DrawString("Segment",       $fTh, $bDark3, 270, $ty + 4)
$g.DrawString("Orders",        $fTh, $bDark3, 415, $ty + 4, $sfR3)
$g.DrawString("Sales",         $fTh, $bDark3, 520, $ty + 4, $sfR3)
$g.DrawString("Profit",        $fTh, $bDark3, 625, $ty + 4, $sfR3)
$g.DrawString("Margin",        $fTh, $bDark3, 726, $ty + 4, $sfR3)
$ty += 25
$rPen3 = New-Object System.Drawing.Pen($LIGHT, 1)
$rk = 1
foreach ($cu in $data.top_customers) {
    $mc = MarginColor $cu.margin
    $mb = New-Object System.Drawing.SolidBrush($mc)
    $g.DrawString("#$rk",      $fTh, $bSl3,   32,  $ty + 2)
    $g.DrawString($cu.name,    $fTh, $bDark3, 76,  $ty + 2)
    $g.DrawString($cu.seg,     $fTd, $bSl3,   270, $ty + 2)
    $g.DrawString("$($cu.orders)", $fTd, $bDark3, 415, $ty + 2, $sfR3)
    $g.DrawString((FmtK $cu.sales),  $fTd, $bDark3, 520, $ty + 2, $sfR3)
    $g.DrawString((FmtK $cu.profit), $fTh, $mb,     625, $ty + 2, $sfR3)
    $g.DrawString(("{0:N1}%" -f $cu.margin), $fTh, $mb, 726, $ty + 2, $sfR3)
    $mb.Dispose()
    $g.DrawLine($rPen3, 26, $ty + 22, 736, $ty + 22)
    $ty += 25; $rk++
}

# Bottom Right: Top Cities Table
Draw-Card $g 758 388 506 318 "Top Cities by Sales & Margin" "Philly, Houston & Chicago bleed margin"
$ty = 420
$g.FillRectangle($hb, 768, $ty, 486, 22); $hb.Dispose()
$g.DrawString("City, State", $fTh, $bDark3, 774, $ty + 4)
$g.DrawString("Sales",       $fTh, $bDark3, 1020, $ty + 4, $sfR3)
$g.DrawString("Profit",      $fTh, $bDark3, 1110, $ty + 4, $sfR3)
$g.DrawString("Margin",      $fTh, $bDark3, 1188, $ty + 4, $sfR3)
$g.DrawString("Disc",        $fTh, $bDark3, 1246, $ty + 4, $sfR3)
$ty += 25
foreach ($ct in $data.top_cities) {
    $mc = MarginColor $ct.margin
    $mb = New-Object System.Drawing.SolidBrush($mc)
    $g.DrawString((Trunc "$($ct.city), $($ct.state)" 24), $fTh, $bDark3, 774, $ty + 2)
    $g.DrawString((FmtK $ct.sales),  $fTd, $bDark3, 1020, $ty + 2, $sfR3)
    $g.DrawString((FmtK $ct.profit), $fTh, $mb,     1110, $ty + 2, $sfR3)
    $g.DrawString(("{0:N1}%" -f $ct.margin), $fTh, $mb, 1188, $ty + 2, $sfR3)
    $g.DrawString(("{0:N0}%" -f $ct.disc),   $fTd, $bSl3, 1246, $ty + 2, $sfR3)
    $mb.Dispose()
    $g.DrawLine($rPen3, 768, $ty + 24, 1254, $ty + 24)
    $ty += 27
}
$rPen3.Dispose()

$c3.bmp.Save((Join-Path $OutDir "customer_analysis.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c3.bmp.Dispose()
