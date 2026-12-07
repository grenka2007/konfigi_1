@echo off
cd /d "%~dp0.."
if not exist .demo mkdir .demo
call run.bat --vfs .demo\deep.zip --log .demo\session.xml --script examples\session.txt
