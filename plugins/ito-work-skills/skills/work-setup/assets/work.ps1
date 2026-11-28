$runtimeTool = Get-Command pdftoppm -ErrorAction SilentlyContinue
$pythonCommand = 'python'
if ($runtimeTool -and $runtimeTool.Source -match '^(.*)\\dependencies\\') {
    $runtimePython = Join-Path $Matches[1] 'dependencies/python/python.exe'
    if (Test-Path -LiteralPath $runtimePython) { $pythonCommand = $runtimePython }
}
$previousEncoding = [Console]::OutputEncoding
$previousPythonEncoding = $env:PYTHONIOENCODING
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $env:PYTHONIOENCODING = 'utf-8'
    & $pythonCommand -B (Join-Path $PSScriptRoot 'workctl.py') --project-root (Get-Location).Path @args
    $resultCode = $LASTEXITCODE
} finally {
    [Console]::OutputEncoding = $previousEncoding
    $env:PYTHONIOENCODING = $previousPythonEncoding
}
exit $resultCode
