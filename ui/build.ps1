param(
    [string]$Destination = (Join-Path $PSScriptRoot "../build"),
    [string]$Scratch = (Join-Path $env:TEMP "fogbound-ui-build"),
    [switch]$SelfTest
)
$ErrorActionPreference = 'Stop'
$Compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
New-Item -ItemType Directory -Path $Scratch,$Destination -Force | Out-Null
$SavedTemp = $env:TEMP
$SavedTmp = $env:TMP
try {
    $env:TEMP = $env:TMP = (Resolve-Path -LiteralPath $Scratch).Path
    $Stencil = Join-Path $Scratch 'Mark.exe'
    $Icon = Join-Path $Scratch 'Fogbound.ico'
    $Exe = Join-Path $Destination 'Fogbound Builder.exe'
    & $Compiler /nologo /optimize+ /target:exe /r:System.Drawing.dll "/out:$Stencil" "$PSScriptRoot\Mark.cs"
    if ($LASTEXITCODE) { throw 'Icon compiler failed' }
    & $Stencil $Icon
    if ($LASTEXITCODE) { throw 'Icon generation failed' }
    $Options = @('/nologo','/optimize+','/r:System.Windows.Forms.dll','/r:System.Drawing.dll',"/win32manifest:$PSScriptRoot\app.manifest","/win32icon:$Icon")
    if ($SelfTest) { $Options += @('/target:exe','/define:SELFTEST') } else { $Options += '/target:winexe' }
    & $Compiler @Options "/out:$Exe" "$PSScriptRoot\Builder.cs" "$PSScriptRoot\Worker.cs"
    if ($LASTEXITCODE) { throw 'UI compiler failed' }
    foreach ($name in @("android.py","engine.py","host.py","source.py","native.py","ndk_runtime.py","scene.py","disc_maps.py","girl.py","toolbox.py","tools.json","layout.json","reference.json","fogbound-source.zip","README.md","LICENSE","NOTICES.md")) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "../$name") -Destination $Destination -Force
    }
    Write-Output $Exe
} finally {
    $env:TEMP = $SavedTemp
    $env:TMP = $SavedTmp
}
