@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creating the Python environment...
  python -m venv .venv
  if errorlevel 1 goto :error
)

.venv\Scripts\python.exe -c "import flask" >nul 2>&1
if errorlevel 1 (
  echo Installing File X-Ray requirements...
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  if errorlevel 1 goto :error
)

echo Starting File X-Ray at http://127.0.0.1:5050
start "" /b cmd /c "timeout /t 2 >nul & start http://127.0.0.1:5050"
.venv\Scripts\python.exe app.py
goto :end

:error
echo File X-Ray could not start. Check the messages above.
pause

:end
endlocal
