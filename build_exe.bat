@echo off
echo Installing dependencies...
pip install -r requirements.txt
echo Building StegoVaultGlass.exe...
pyinstaller --noconfirm --onefile --windowed --collect-all tkinterdnd2 --name "StegoVaultGlass" stego_vault_glass.py
echo Done! Check the dist\ folder.
pause
