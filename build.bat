@echo off
echo ========================================
echo Certificate Manager - Build Script
echo ========================================
echo.

echo [1/4] Cleaning previous build files...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"
echo Done.
echo.

echo [2/4] Installing/Updating dependencies...
pip install -r requirements.txt
echo Done.
echo.

echo [3/4] Building executable with PyInstaller...
pyinstaller Certificate_Manager.spec --clean
echo Done.
echo.

echo [4/4] Checking build result...
if exist "dist\Certificate_Manager.exe" (
    echo.
    echo ========================================
    echo BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Executable created at: dist\Certificate_Manager.exe
    echo.
    echo You can now run the application from the dist folder.
    echo.
) else (
    echo.
    echo ========================================
    echo BUILD FAILED!
    echo ========================================
    echo.
    echo Please check the error messages above.
    echo.
)

pause
