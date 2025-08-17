@echo off
echo ================================================
echo VAKYAM AI - Setup Script for Windows
echo ================================================

echo.
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo.
echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing compatible numpy first...
pip install "numpy<2.0.0"

echo.
echo Installing requirements...
pip install -r requirements.txt

echo.
echo Creating necessary directories...
mkdir logs 2>nul
mkdir .cache 2>nul
mkdir .cache\huggingface 2>nul
mkdir static\uploads 2>nul
mkdir monitoring 2>nul

echo.
echo Setup completed successfully!
echo.
echo To start the application:
echo   1. Activate virtual environment: venv\Scripts\activate.bat
echo   2. Run: python start.py
echo.
echo For Rasa functionality, also run:
echo   1. rasa run --enable-api --cors "*"
echo   2. rasa run actions
echo.
pause