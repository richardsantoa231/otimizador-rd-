@echo off
REM Reduz a tolerancia de latencia do monitor (DXGKrnl).
REM Escreve em HKLM, por isso precisa ser executado como Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

Reg.exe add "HKLM\SYSTEM\CurrentControlSet\Services\DXGKrnl" /v "MonitorLatencyTolerance" /t REG_DWORD /d "0" /f
if errorlevel 1 exit /b 1
Reg.exe add "HKLM\SYSTEM\CurrentControlSet\Services\DXGKrnl" /v "MonitorRefreshLatencyTolerance" /t REG_DWORD /d "0" /f
exit /b %errorlevel%
