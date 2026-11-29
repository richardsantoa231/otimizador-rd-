@echo off
REM Prioriza o tempo de resposta do sistema (SystemResponsiveness = 0).
REM Escreve em HKLM, por isso precisa ser executado como Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

Reg.exe add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile" /v "SystemResponsiveness" /t REG_DWORD /d "0" /f
exit /b %errorlevel%
