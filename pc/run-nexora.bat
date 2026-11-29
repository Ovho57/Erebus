@echo off
title NEXORA Desktop
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 nexora_desktop.py
) else (
    python nexora_desktop.py
)
if errorlevel 1 (
    echo.
    echo NEXORA could not start. Check that Python 3 is installed with Tcl/Tk.
    pause
)
