@echo off
REM Ajustes de NTFS indicados para HDD (menos escrita em disco).
REM Antes: pedia uma opcao no teclado (travava dentro do app) e abria um link
REM do Instagram. Agora aplica direto e nao abre nada.
REM Precisa ser executado como Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

fsutil behavior set disableLastAccess 2
fsutil behavior set disable8dot3 0
exit /b %errorlevel%
