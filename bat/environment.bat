echo "Installing python 3.11 site-packages..."
SET CURRENT_ROOT=%~dp0
SET "PIPELINE_ROOT=%CURRENT_ROOT:~0,-5%"

if /i "%CURRENT_ROOT:~0,2%"=="Z:" (
    echo Root starts with Z:
    SET INSTALL_ROOT="Z:\virtual_env"
) else (
    FOR %%I IN ("%PIPELINE_ROOT%") DO SET INSTALL_ROOT=%%~dpI
    echo Root does not start with Z:
)

SET SITE_PACKAGES_311=%INSTALL_ROOT%\python311
SET SITE_PACKAGES_311_NOPYSIDE=%INSTALL_ROOT%\python311_nopyside

py -3.11 -m venv %SITE_PACKAGES_311%
"C:/Python/python311/python.exe" -m pip install -r "%PIPELINE_ROOT%/requirements/requirements311.txt" --target %SITE_PACKAGES_311%\Lib\site-packages

py -3.11 -m venv %SITE_PACKAGES_311_NOPYSIDE%
"C:/Python/python311/python.exe" -m pip install -r "%PIPELINE_ROOT%/requirements/requirements311_nopyside.txt" --target %SITE_PACKAGES_311_NOPYSIDE%\Lib\site-packages

pause
