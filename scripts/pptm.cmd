@echo off
rem pptm.cmd FILES... : pptm.py on Windows. Pages, a folder or a presentation can also be dropped on this file.
rem It uses the Python of this PC, 3.9 or newer (PPTHTML_PYTHON names one). Where there is none, it fetches the official
rem package of Python 3.13 from nuget.org into %LOCALAPPDATA%\ppt-html\python: 15 MB, no administrator, nothing else changes.
setlocal
set "OWN=%LOCALAPPDATA%\ppt-html\python"
set "PY="
for %%p in ("%PPTHTML_PYTHON%" python py python3 "%OWN%\tools\python.exe") do if not defined PY %%p -c "import sys;sys.exit(sys.version_info<(3,9))" >nul 2>nul && set "PY=%%p"
if defined PY goto run

set "NAME=python"
set "SUM=dce409744b088f94c6e37ba41f8100c384c27e029e843237364c602d30d475e5"
if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "NAME=pythonarm64"
if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "SUM=aaa8c60c0adffde214ebd13e19bd79289aedb6452b4883eb08a59592c008456b"
echo There is no Python on this PC: fetching it (15 MB) into %OWN%
mkdir "%OWN%" 2>nul
curl -fsSL -o "%OWN%\python.zip" "https://api.nuget.org/v3-flatcontainer/%NAME%/3.13.17/%NAME%.3.13.17.nupkg" && certutil -hashfile "%OWN%\python.zip" SHA256 | find /i "%SUM%" >nul && tar -xf "%OWN%\python.zip" -C "%OWN%" tools && set PY="%OWN%\tools\python.exe"
del "%OWN%\python.zip" 2>nul
if defined PY goto run
echo That did not work. Install Python once, then run this again:  winget install -e --id Python.Python.3.13
exit /b 9

:run
%PY% "%~dp0pptm.py" %*
set "CODE=%ERRORLEVEL%"
rem a window that Windows opened only for this file stays for a minute, so that the answer can be read
set "HOW=%cmdcmdline:"='%"
if not "%HOW:/c ''=%"=="%HOW%" timeout /t 60
exit /b %CODE%
