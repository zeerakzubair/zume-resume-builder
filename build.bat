@echo off
REM Resume Editor Build Script
REM Author: Zeerak Zubair <zubairzeerak@gmail.com>
REM
REM This script builds a standalone EXE using PyInstaller
REM

echo ============================================
echo   Zume Build Script
echo   By Zeerak Zubair
echo ============================================
echo.

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        pause
        exit /b 1
    )
)

echo.
echo Cleaning previous build...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo Building Zume.exe...
echo This may take a few minutes...
echo.

pyinstaller resume_editor.spec

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Build Successful!
echo ============================================
echo.
echo Output: dist\Zume.exe
echo.

REM Show file size
for %%A in ("dist\Zume.exe") do (
    set size=%%~zA
    echo Size: %%~zA bytes
)

echo.
echo Right-click the EXE and select Properties ^> Details
echo to verify the publisher information.
echo.

pause
