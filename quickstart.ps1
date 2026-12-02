$launcher = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (!(Test-Path $launcher)) { $launcher = "python" }
& $launcher (Join-Path $PSScriptRoot "quickstart.py") @args
exit $LASTEXITCODE
