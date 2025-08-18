@echo off
echo 🚀 Iniciando SmartRecycle Backend...
echo.

cd backend
echo 📁 Diretório: %CD%
echo.

echo 🔧 Ativando ambiente virtual...
call .venv\Scripts\activate.bat
echo.

echo 🐍 Iniciando servidor...
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
