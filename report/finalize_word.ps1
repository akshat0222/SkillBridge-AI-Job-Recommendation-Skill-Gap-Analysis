param(
    [string]$Docx = (Join-Path $PSScriptRoot "SkillBridge_Project_Report.docx"),
    [string]$Pdf = (Join-Path $PSScriptRoot "SkillBridge_Project_Report.pdf")
)

function ConvertTo-Roman([int]$n) {
    $map = @(@(1000, "m"), @(900, "cm"), @(500, "d"), @(400, "cd"), @(100, "c"), @(90, "xc"), @(50, "l"), @(40, "xl"), @(10, "x"), @(9, "ix"), @(5, "v"), @(4, "iv"), @(1, "i"))
    $out = ""
    foreach ($pair in $map) { while ($n -ge $pair[0]) { $out += $pair[1]; $n -= $pair[0] } }
    return $out
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open((Resolve-Path $Docx).Path)
    $doc.Repaginate()
    $names = @($doc.Bookmarks | ForEach-Object { $_.Name })
    $filled = 0
    foreach ($name in $names) {
        if (-not $name.StartsWith("pg_")) { continue }
        $target = $name.Substring(3)
        if (-not $doc.Bookmarks.Exists($target)) { Write-Output "missing target $target"; continue }
        $range = $doc.Bookmarks.Item($target).Range
        $page = [int]$range.Information(1)
        $label = if ($range.Sections.Item(1).Index -eq 1) { ConvertTo-Roman $page } else { "$page" }
        $doc.Bookmarks.Item($name).Range.InsertAfter($label)
        $filled++
    }
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    Write-Output "page numbers filled: $filled, pages: $($doc.ComputeStatistics(2))"
    $doc.Save()
    $doc.SaveAs2([ref]$Pdf, [ref]17)
    $doc.Close([ref]0)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
