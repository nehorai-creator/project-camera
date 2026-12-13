@echo off
chcp 65001 > nul
echo ========================================
echo   Auto Git Commit ^& Push
echo ========================================
echo.

if exist "..\מצלמת אבטחה מוצפנת שרת" (
    echo [+] Syncing server folder...
    robocopy "..\מצלמת אבטחה מוצפנת שרת" "מצלמת אבטחה מוצפנת שרת" /MIR /XD __pycache__ > nul
    if errorlevel 8 (
        echo [!] Failed to sync server folder!
        pause
        exit /b 1
    )
)

git status -s

echo.
set /p msg="Enter commit message (or press Enter for 'Auto update'): "
if "%msg%"=="" set msg=Auto update

echo.
echo [+] Adding all changes...
git add -A

git diff --cached --quiet
if errorlevel 1 (
    echo [+] Committing...
    git commit -m "%msg%"
    if errorlevel 1 (
        echo [!] Commit failed!
        pause
        exit /b 1
    )
) else (
    echo [i] No new changes to commit.
)

echo [+] Pushing to GitHub...
git push origin HEAD:master
if errorlevel 1 (
    echo [!] Push failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Done!
echo ========================================
pause
