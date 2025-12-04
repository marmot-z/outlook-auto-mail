# powershell -ExecutionPolicy Bypass -File .\build.ps1 

Set-Location $PSScriptRoot
If (Test-Path dist) { Remove-Item -Recurse -Force dist }
New-Item -ItemType Directory dist | Out-Null
python -m PyInstaller --onefile --windowed --name OutlookAutoMail --distpath dist --hidden-import win32com.client --hidden-import pywintypes --collect-submodules win32com gui_main.py
Copy-Item settings.properties dist -Force
Compress-Archive -Path "dist\OutlookAutoMail.exe","dist\settings.properties" -DestinationPath "dist\OutlookAutoMail.zip" -Force

Get-ChildItem dist | Select-Object Name, Length
