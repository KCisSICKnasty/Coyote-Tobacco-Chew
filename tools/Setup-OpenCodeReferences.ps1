$ErrorActionPreference = "Stop"

$RefRoot = "F:\Claude\Sources\Reference"
$ConfigPath = "D:\Claude\coyote tobacco chew\opencode.json"

$Repos = @(
    @{
        Key = "commonlibf4"
        Url = "https://github.com/alandtse/CommonLibF4"
        Folder = "CommonLibF4"
        Description = "FO4 struct layouts and runtime offsets (reference only, never link)"
    },
    @{
        Key = "commonlibf4-ng"
        Url = "https://github.com/shad0wshayd3-FO4/CommonLibF4"
        Folder = "CommonLibF4-shad0w"
        Description = "Alternative FO4 NG/AE struct definitions and offsets (reference only)"
    },
    @{
        Key = "addictol"
        Url = "https://github.com/Dear-Modding-FO4/Addictol"
        Folder = "Addictol"
        Description = "Hook overlap and MemoryManager allocator compatibility checks"
    },
    @{
        Key = "f4se-dev"
        Url = "https://github.com/ianpatt/f4se"
        Folder = "F4SE-dev"
        Description = "Lightweight x64 trampoline hooks and multi-runtime F4SE examples"
    },
    @{
        Key = "gc-bug-fix"
        Url = "https://github.com/Nukem9/fallout4-gc-bug-fix"
        Folder = "fallout4-gc-bug-fix"
        Description = "Low-overhead Papyrus VM hooking reference"
    },
    @{
        Key = "openfallout4"
        Url = "https://github.com/ZehMatt/OpenFallout4"
        Folder = "OpenFallout4"
        Description = "MIT-licensed Fallout 4 reverse-engineering patterns"
    },
    @{
        Key = "clibutil"
        Url = "https://github.com/powerof3/CLibUtil"
        Folder = "CLibUtil"
        Description = "MIT-licensed pattern scanning and hashing header utilities"
    },
    @{
        Key = "xedit-defs"
        Url = "https://github.com/TES5Edit/TES5Edit"
        Folder = "TES5Edit"
        Description = "Canonical wbDefinitionsFO4.pas record and subrecord layouts"
    },
    @{
        Key = "champollion"
        Url = "https://github.com/Orvid/Champollion"
        Folder = "Champollion"
        Description = "PEX Papyrus bytecode structure and decompiler reference"
    },
    @{
        Key = "nifxml"
        Url = "https://github.com/niftools/nifxml"
        Folder = "nifxml"
        Description = "NIF mesh binary layout specifications"
    }
)

if (-not (Test-Path -Path $RefRoot)) {
    New-Item -ItemType Directory -Path $RefRoot -Force | Out-Null
}

foreach ($Repo in $Repos) {
    $TargetDir = Join-Path -Path $RefRoot -ChildPath $Repo.Folder
    if (-not (Test-Path -Path $TargetDir)) {
        Write-Host "Cloning $($Repo.Key)..."
        git clone --depth 1 --single-branch $Repo.Url $TargetDir
    } else {
        Write-Host "Exists: $($Repo.Key) at $TargetDir"
    }
}

$Config = [ordered]@{
    '$schema' = "https://opencode.ai/config.json"
}

if (Test-Path -Path $ConfigPath) {
    $RawJson = Get-Content -Path $ConfigPath -Raw
    if (-not [string]::IsNullOrWhiteSpace($RawJson)) {
        $Parsed = $RawJson | ConvertFrom-Json
        foreach ($Prop in $Parsed.PSObject.Properties) {
            $Config[$Prop.Name] = $Prop.Value
        }
    }
}

if (-not $Config.Contains("references") -or $null -eq $Config["references"]) {
    $Config["references"] = [ordered]@{}
} else {
    $ExistingRefs = [ordered]@{}
    foreach ($Prop in $Config["references"].PSObject.Properties) {
        $ExistingRefs[$Prop.Name] = $Prop.Value
    }
    $Config["references"] = $ExistingRefs
}

foreach ($Repo in $Repos) {
    $NormalizedPath = (Join-Path -Path $RefRoot -ChildPath $Repo.Folder) -replace '\\', '/'
    $Config["references"][$Repo.Key] = [ordered]@{
        path = $NormalizedPath
        description = $Repo.Description
    }
}

$ConfigDir = Split-Path -Path $ConfigPath -Parent
if (-not (Test-Path -Path $ConfigDir)) {
    New-Item -ItemType Directory -Path $ConfigDir -Force | Out-Null
}

$Config | ConvertTo-Json -Depth 10 | Set-Content -Path $ConfigPath -Encoding UTF8
Write-Host "Updated $ConfigPath successfully."
