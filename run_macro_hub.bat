@echo off
cd /d "%~dp0"
if exist "dist\Gorianne's PvP Macro.exe" (
  start "" "dist\Gorianne's PvP Macro.exe"
) else (
  python macro_hub.py
)
