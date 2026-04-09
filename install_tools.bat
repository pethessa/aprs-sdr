@echo off
REM APRS Tools Installer (Batch Version)
REM Run as Administrator

echo Installing Scoop package manager...
powershell -Command "Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser; iwr -useb get.scoop.sh | iex"

echo Adding scoop buckets...
scoop bucket add main
scoop bucket add extras

echo Installing rtl-sdr tools...
scoop install rtl-sdr

echo Installing direwolf...
powershell -ExecutionPolicy Bypass -File "%~dp0install_tools.ps1"

echo.
echo Installation complete!
echo Run 'python aprs_receiver_cli.py' to start receiving APRS packets.
pause