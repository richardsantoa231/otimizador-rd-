@echo off
REM Limpeza de arquivos temporarios do Windows e do usuario.
REM Creditos originais: KLx FF
REM Corrigido: faltava o comando "del" na 2a linha; removidos deltree, WIN386.SWP
REM (comandos do Windows 9x), a limpeza dos logs de eventos e o Prefetch.
REM Precisa ser executado como Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

echo Limpando %SystemRoot%\Temp ...
del /s /f /q "%SystemRoot%\Temp\*.*" >nul 2>&1
for /d %%D in ("%SystemRoot%\Temp\*") do rd /s /q "%%D" >nul 2>&1

echo Limpando %TEMP% ...
del /s /f /q "%TEMP%\*.*" >nul 2>&1
for /d %%D in ("%TEMP%\*") do rd /s /q "%%D" >nul 2>&1

echo Concluido. Arquivos em uso pelo Windows foram mantidos.
exit /b 0
