@echo off
REM PyInstaller 단일 실행 파일 빌드(아이콘 포함)
REM 가상환경에서 실행 권장

pyinstaller ^
  --name "UPC-Detector" ^
  --onefile ^
  --windowed ^
  --icon assets\app.ico ^
  --paths src ^
  src\app.py

echo.
echo Build finished. Check the dist folder.
