@echo off
setlocal
set "NODE_MAJOR="
where node >nul 2>nul
if not errorlevel 1 for /f %%v in ('node -p "process.versions.node.split('.')[0]" 2^>nul') do set "NODE_MAJOR=%%v"
if not defined NODE_MAJOR goto check_py
if %NODE_MAJOR% LSS 18 goto check_py
goto use_node

:check_py
set "PY_VERSION="
where py >nul 2>nul
if not errorlevel 1 for /f %%v in ('py -3 -c "import sys; print(sys.version_info.major * 100 + sys.version_info.minor)" 2^>nul') do set "PY_VERSION=%%v"
if not defined PY_VERSION goto check_python
if %PY_VERSION% LSS 310 goto check_python
goto use_py

:check_python
set "PY_VERSION="
where python >nul 2>nul
if not errorlevel 1 for /f %%v in ('python -c "import sys; print(sys.version_info.major * 100 + sys.version_info.minor)" 2^>nul') do set "PY_VERSION=%%v"
if not defined PY_VERSION goto unsupported
if %PY_VERSION% LSS 310 goto unsupported
goto use_python

:unsupported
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
