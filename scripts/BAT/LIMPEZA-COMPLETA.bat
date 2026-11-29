@echo off
setlocal enableextensions
REM LIMPEZA COMPLETA - Windows 10 e 11.
REM Reune os antigos ClearTemp, DELETAR-ARQUIVOS-TEMPORARIOS, Limpador de Cache,
REM LIMPAR PC, LIMPEZA 01 e LIMPEZA 02 (creditos originais: JN XP, KLx FF).
REM Apaga so o CONTEUDO das pastas (as pastas ficam, com as permissoes do Windows).
REM Nao esvazia a Lixeira, nao apaga cookies nem logs de eventos do Windows.
REM Precisa ser executado como Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

echo [1/5] Pastas temporarias...
call :limpar "%SystemRoot%\Temp"
call :limpar "%TEMP%"

echo [2/5] Relatorios de erro e dumps de falha...
call :limpar "%ProgramData%\Microsoft\Windows\WER\ReportArchive"
call :limpar "%ProgramData%\Microsoft\Windows\WER\ReportQueue"
call :limpar "%LOCALAPPDATA%\Microsoft\Windows\WER"
call :limpar "%LOCALAPPDATA%\CrashDumps"
call :limpar "%SystemRoot%\Minidump"
del /f /q "%SystemRoot%\MEMORY.DMP" >nul 2>&1

echo [3/5] Cache de downloads do Windows Update...
set WU=0
sc query wuauserv | findstr /i "RUNNING" >nul && set WU=1
if %WU%==1 net stop wuauserv >nul 2>&1
call :limpar "%SystemRoot%\SoftwareDistribution\Download"
if %WU%==1 net start wuauserv >nul 2>&1
powershell -NoProfile -Command "Delete-DeliveryOptimizationCache -Force" >nul 2>&1

echo [4/5] Logs antigos do Windows...
del /q "%SystemRoot%\Logs\CBS\*.log" >nul 2>&1
del /q "%SystemRoot%\Logs\MoSetup\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Panther\*.log" >nul 2>&1
del /s /q "%SystemRoot%\inf\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Logs\*.log" >nul 2>&1
del /s /q "%SystemRoot%\SoftwareDistribution\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Microsoft.NET\*.log" >nul 2>&1
del /s /q "%LOCALAPPDATA%\Microsoft\Windows\WebCache\*.log" >nul 2>&1
del /s /q "%LOCALAPPDATA%\Microsoft\Windows\SettingSync\*.log" >nul 2>&1

echo [5/5] Cache de DNS...
ipconfig /flushdns >nul 2>&1

echo Concluido. Arquivos em uso pelo Windows foram mantidos.
exit /b 0

:limpar
REM Apaga o conteudo da pasta %~1. Ignora caminho vazio ou a raiz do disco.
if "%~1"=="" goto :eof
if "%~1"=="\" goto :eof
if /i "%~1"=="%SystemDrive%" goto :eof
if not exist "%~1\" goto :eof
del /s /f /q "%~1\*.*" >nul 2>&1
for /d %%D in ("%~1\*") do rd /s /q "%%D" >nul 2>&1
goto :eof
