@echo off
echo ============================================
echo   Convrr - Build Pipeline
echo ============================================
echo.

echo [1/3] Temizleniyor...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist installer_output rmdir /s /q installer_output
echo       Tamam.
echo.

echo [2/3] PyInstaller ile .exe olusturuluyor...
python -m PyInstaller build.spec --noconfirm
if errorlevel 1 (
    echo HATA: PyInstaller basarisiz!
    pause
    exit /b 1
)
echo       .exe olusturuldu: dist\Convrr\Convrr.exe
echo.

echo [3/3] Inno Setup ile installer olusturuluyor...
where iscc >nul 2>&1
if errorlevel 1 (
    if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
    ) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
        "C:\Program Files\Inno Setup 6\ISCC.exe" installer.iss
    ) else (
        echo UYARI: Inno Setup bulunamadi!
        echo Inno Setup yuklemek icin: winget install JRSoftware.InnoSetup
        echo Installer olmadan sadece .exe kullanilabilir: dist\Convrr\Convrr.exe
        echo.
        goto done
    )
) else (
    iscc installer.iss
)

if errorlevel 1 (
    echo HATA: Installer olusturulamadi!
    pause
    exit /b 1
)
echo       Installer olusturuldu: installer_output\Convrr_Setup_1.0.0.exe
echo.

:done
echo ============================================
echo   Build tamamlandi!
echo ============================================
echo.
echo   Calistirilabilir: dist\Convrr\Convrr.exe
if exist installer_output\Convrr_Setup_1.0.0.exe (
    echo   Installer:        installer_output\Convrr_Setup_1.0.0.exe
)
echo.
pause
