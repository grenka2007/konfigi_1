@echo off
setlocal
set "DEMO_ROOT=/"
cd /d "%~dp0.."
python examples\images.py || exit /b 1
for %%i in (minimal files deep) do (
  call run.bat --vfs .demo\%%i.zip --log .demo\session-%%i.xml --script examples\session.txt
)
