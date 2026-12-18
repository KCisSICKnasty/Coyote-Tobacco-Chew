param(
    [string]$Data = "",
    [string]$PluginsTxt = "",
    [string]$WritePlan = ""
)
$ErrorActionPreference = "Stop"

function Read-U32([byte[]]$b, [int]$o) {
    return [uint32]$b[$o] -bor ([uint32]$b[$o + 1] -shl 8) -bor ([uint32]$b[$o + 2] -shl 16) -bor ([uint32]$b[$o + 3] -shl 24)
}

function Get-PluginScan([string]$Path) {
    $r = [ordered]@{
        Masters = 0; Records = 0; MaxLocal = 0; Light = $false; Master = $false
        Eligible = $false; Reason = ""
    }
    try {
        $fs = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read,
            ([System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete))
    } catch {
        $r.Reason = "cannot open"
        return $r
    }
    try {
        $len = $fs.Length
        $h = New-Object byte[] 24
        if ($len -lt 24 -or $fs.Read($h, 0, 24) -ne 24) { $r.Reason = "not a TES4 plugin"; return $r }
        if ([System.Text.Encoding]::ASCII.GetString($h, 0, 4) -ne "TES4") { $r.Reason = "not a TES4 plugin"; return $r }
        $headerSize = Read-U32 $h 4
        if ($headerSize + 24 -gt $len) { $r.Reason = "truncated header"; return $r }
        $flags = Read-U32 $h 8
        $r.Light = (($flags -band 0x200) -ne 0)
        $r.Master = (($flags -band 0x1) -ne 0)
        if ($r.Light) { $r.Reason = "already flagged light"; return $r }
        if ($r.Master) { $r.Reason = "master file"; return $r }
        $hb = New-Object byte[] $headerSize
        $fs.Position = 24
        $fs.Read($hb, 0, $headerSize) | Out-Null
        $masters = 0
        $at = 0
        while ($at + 6 -le $headerSize) {
            $size = [int]$hb[$at + 4] -bor ([int]$hb[$at + 5] -shl 8)
            if ([System.Text.Encoding]::ASCII.GetString($hb, $at, 4) -eq "MAST") { $masters++ }
            $at += 6 + $size
        }
        $r.Masters = $masters
        if ($masters -gt 0xFD) { $r.Reason = "more than 253 masters"; return $r }
        $records = 0
        $maxLocal = 0
        $cell = $false
        $pos = [int64](24 + $headerSize)
        while ($pos + 24 -le $len) {
            $fs.Position = $pos
            $fs.Read($h, 0, 24) | Out-Null
            $sig = [System.Text.Encoding]::ASCII.GetString($h, 0, 4)
            if ($sig -eq "GRUP") { $pos += 24; continue }
            foreach ($c in $h[0..3]) {
                if ($c -lt 0x20 -or $c -gt 0x7E) { $r.Reason = "unknown record signature at $pos"; return $r }
            }
            $dataSize = Read-U32 $h 4
            $formId = Read-U32 $h 12
            if ($pos + 24 + $dataSize -gt $len) { $r.Reason = "truncated record data"; return $r }
            if (($formId -shr 24) -eq $masters) {
                $records++
                $local = $formId -band 0xFFFFFF
                if ($local -gt $maxLocal) { $maxLocal = $local }
                if ($sig -eq "CELL") { $cell = $true }
            }
            $pos += 24 + $dataSize
        }
        $r.Records = $records
        $r.MaxLocal = $maxLocal
        if ($cell) { $r.Reason = "adds CELL records" }
        elseif ($records -gt 0xFFE) { $r.Reason = "$records new records over 4094" }
        elseif ($maxLocal -gt 0xFFF) { $r.Reason = ("local ID 0x{0:X} over 0xFFF" -f $maxLocal) }
        else { $r.Eligible = $true; $r.Reason = "ok" }
        return $r
    } finally {
        $fs.Dispose()
    }
}

if (-not $Data) {
    $exe = "D:\SteamLibrary\steamapps\common\Fallout 4\Fallout4.exe"
    if (Test-Path $exe) { $Data = Join-Path (Split-Path $exe) "Data" }
    else { Write-Host "Pass -Data <path to the Fallout 4 Data folder>."; exit 2 }
}
if (-not $PluginsTxt) {
    $candidates = @(
        (Join-Path $env:LOCALAPPDATA "Fallout4\plugins.txt"),
        (Join-Path $env:LOCALAPPDATA "Fallout4\Plugins.txt")
    )
    foreach ($c in $candidates) { if (Test-Path $c) { $PluginsTxt = $c; break } }
}
if (-not $PluginsTxt -or -not (Test-Path $PluginsTxt)) {
    Write-Host "Pass -PluginsTxt <path to plugins.txt>."
    exit 2
}

$order = @()
foreach ($line in Get-Content $PluginsTxt) {
    $name = $line.Trim()
    if (-not $name -or $name.StartsWith("#")) { continue }
    if ($name.StartsWith("*")) { $name = $name.Substring(1) }
    if ($order -notcontains $name) { $order += $name }
}

$full = 0
$light = 0
$promote = 0
$refused = 0
$missing = 0
$plan = @()
$rows = @()
foreach ($name in $order) {
    $path = Join-Path $Data $name
    if (-not (Test-Path $path)) { $missing++; $rows += ,@($name, "missing", ""); continue }
    $scan = Get-PluginScan $path
    if ($scan.Light) {
        $light++
        $rows += ,@($name, "light", "")
        continue
    }
    if ($full -lt 254) {
        $full++
        $rows += ,@($name, "full $($full - 1)", "")
        continue
    }
    if ($scan.Eligible) {
        $promote++
        $light++
        $plan += $name
        $rows += ,@($name, "PROMOTE", "light slot $light")
    } else {
        $refused++
        $rows += ,@($name, "REFUSE", $scan.Reason)
    }
}

$flagged = @($rows | Where-Object { $_[1] -eq "REFUSE" -or $_[1] -eq "PROMOTE" -or $_[1] -eq "missing" })
Write-Host ""
if ($flagged.Count -eq 0) {
    Write-Host "Every plugin fits in a full slot. Nothing needs promotion."
} else {
    $width = 12
    foreach ($r in $flagged) { if ($r[0].Length -gt $width) { $width = $r[0].Length } }
    Write-Host ("{0,-$width}  {1,-10}  {2}" -f "plugin", "state", "detail")
    foreach ($r in $flagged) {
        if ($r[1] -eq "REFUSE") { Write-Host ("{0,-$width}  {1,-10}  {2}" -f $r[0], $r[1], $r[2]) -ForegroundColor Red }
        elseif ($r[1] -eq "PROMOTE") { Write-Host ("{0,-$width}  {1,-10}  {2}" -f $r[0], $r[1], $r[2]) -ForegroundColor Yellow }
        else { Write-Host ("{0,-$width}  {1,-10}" -f $r[0], $r[1]) -ForegroundColor DarkGray }
    }
}
Write-Host ""
Write-Host "load order entries : $($order.Count)"
Write-Host "full plugins used  : $full of 254"
Write-Host "light plugins      : $light of 4096"
Write-Host "needs promotion    : $promote"
Write-Host "cannot be promoted : $refused"
Write-Host "missing files      : $missing"
if ($refused -gt 0) {
    Write-Host ""
    Write-Host "Refused plugins are past the 254th full slot and cannot load with a full index."
    Write-Host "Merge, remove or reorder them, or the load order will collide."
}

if ($WritePlan) {
    $lines = @("# Coyote light promotion plan", "# one plugin file name per line")
    $lines += $plan
    Set-Content -Path $WritePlan -Value $lines -Encoding ASCII
    Write-Host ""
    Write-Host "wrote $WritePlan"
}
