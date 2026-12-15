@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -m venv .venv
if errorlevel 1 goto fail
goto install
:python
python -m venv .venv
if errorlevel 1 goto fail
:install
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
if /I "%~1"=="lan" goto lan
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost
if errorlevel 1 goto fail
exit /b
:lan
".venv\Scripts\python.exe" lan.py
if errorlevel 1 goto fail
exit /b
:fail
echo Kiem tra Python 3.12 va ket noi mang. Xem loi o tren.
pause
