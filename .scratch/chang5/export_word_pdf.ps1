$ErrorActionPreference = "Stop"
$docxPath = (Resolve-Path "c:\Users\NHAN TAI\odoo crm thanh hằng\output_nopbai\Nhom06_Report.docx").Path
$pdfPath  = "c:\Users\NHAN TAI\odoo crm thanh hằng\output_nopbai\Nhom06_Report.pdf"
$bcDocx   = "c:\Users\NHAN TAI\odoo crm thanh hằng\output_baocao\Nhom06_Report.docx"
$bcPdf    = "c:\Users\NHAN TAI\odoo crm thanh hằng\output_baocao\Nhom06_Report.pdf"

$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($docxPath)
    $doc.Repaginate()
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    foreach ($tof in $doc.TablesOfFigures) {
        $tof.Update()
    }
    $doc.Repaginate()
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    $doc.ExportAsFixedFormat($pdfPath, 17)
    Write-Output "PASS: Updated TOC/Fields & exported PDF -> $pdfPath"
} finally {
    if ($doc -ne $null) { $doc.Close([ref]$false) }
    if ($word -ne $null) { $word.Quit([ref]$false) }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
Copy-Item -Path $docxPath -Destination $bcDocx -Force
Copy-Item -Path $pdfPath -Destination $bcPdf -Force
Write-Output "COPIED to output_baocao"
