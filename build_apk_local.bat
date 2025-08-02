@echo off
echo ========================================
echo Stock Analysis Android App - Local Build
echo ========================================
echo.

echo Checking Python environment...
python --version
if %errorlevel% neq 0 (
    echo Error: Python not installed
    pause
    exit /b 1
)

echo.
echo Trying to install buildozer...
pip install buildozer
if %errorlevel% neq 0 (
    echo Warning: buildozer installation failed (Windows compatibility issue)
    echo.
    echo Recommended alternative solutions:
    echo 1. WSL2 build (recommended)
    echo 2. Docker build
    echo 3. GitHub Actions cloud build
    echo.
    echo Trying to install python-for-android...
    pip install python-for-android
    if %errorlevel% neq 0 (
        echo Error: Cannot build Android APK directly on Windows
        echo.
        echo Please use one of the following solutions:
        echo.
        echo Solution 1 - WSL2 build:
        echo   wsl --install -d Ubuntu
        echo   Then run build commands in WSL2
        echo.
        echo Solution 2 - Docker build:
        echo   Run build_apk_docker.bat
        echo.
        echo Solution 3 - GitHub Actions:
        echo   Upload project to GitHub for automatic APK build
        echo.
        pause
        exit /b 1
    )
)

echo.
echo Checking buildozer configuration...
if not exist "buildozer.spec" (
    echo Error: buildozer.spec configuration file not found
    pause
    exit /b 1
)

echo.
echo Starting APK build...
buildozer android debug
if %errorlevel% neq 0 (
    echo Build failed, trying to clean and rebuild...
    buildozer android clean
    buildozer android debug
    if %errorlevel% neq 0 (
        echo Error: APK build failed
        echo Please check build logs or use alternative build solutions
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo Build completed!
echo ========================================
echo.

if exist "bin\*.apk" (
    echo APK file generated:
    dir bin\*.apk
    echo.
    echo Installation method:
    echo 1. Transfer APK file to Android device
    echo 2. Enable "Unknown sources" installation on device
    echo 3. Click APK file to install
) else (
    echo Warning: Generated APK file not found
    echo Please check bin directory or build logs
)

echo.
echo Press any key to exit...
pause >nul