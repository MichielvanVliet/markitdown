@echo off
REM Build a standalone MarkItDownGUI.exe on Windows.
REM Run this from a Command Prompt inside this folder.

python -m pip install -r requirements.txt
if errorlevel 1 goto :error

python -m PyInstaller markitdown_gui.spec --clean
if errorlevel 1 goto :error

echo.
echo Done. Find MarkItDownGUI.exe in the "dist" folder.
goto :eof

:error
echo Build failed.
exit /b 1
