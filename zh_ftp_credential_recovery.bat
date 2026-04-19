@echo off
title ZeddiHub — FTP Credential Recovery
chcp 65001 > nul

python --version > nul 2>&1
if errorlevel 1 (
    echo.
    echo  [ERROR] Python is not installed or not in PATH.
    echo  Download from https://python.org
    echo.
    pause
    exit /b 1
)

python -c "import colorama" > nul 2>&1
if errorlevel 1 (
    echo  Installing colorama...
    pip install colorama --quiet
)

python "%~dp0zh_ftp_credential_recovery.py"
if errorlevel 1 (
    echo.
    echo  [ERROR] Script exited with an error.
    pause
)
