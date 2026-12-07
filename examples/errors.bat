@echo off
cd /d "%~dp0.."
if not exist .demo mkdir .demo
call run.bat --vfs .demo\minimal.zip --log .demo\errors.xml --script examples\session.txt
