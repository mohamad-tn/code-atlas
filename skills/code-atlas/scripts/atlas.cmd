@echo off
setlocal
where node >nul 2>nul
if not errorlevel 1 goto use_node
where py >nul 2>nul
if not errorlevel 1 goto use_py
where python >nul 2>nul
if not errorlevel 1 goto use_python
echo Code Atlas requires Node.js 18+ or Python 3.10+. 1>&2
exit /b 127

:use_node
node "%~dp0atlas.mjs" %*
exit /b %errorlevel%

:use_py
py -3 "%~dp0atlas.py" %*
exit /b %errorlevel%

:use_python
python "%~dp0atlas.py" %*
exit /b %errorlevel%
