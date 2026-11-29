@echo off
REM Ajustes de temporizador e inicializacao (bcdedit) para reduzir input lag.
REM Opcoes que o Windows nao aceita sao ignoradas e listadas; as demais valem.
REM Removidos: increaseuserva (valor invalido, o maximo e 3072) e nolowmem (so x86).
REM Atencao: "hypervisorlaunchtype off" desliga Hyper-V/WSL2/Docker/Sandbox.
REM Precisa ser executado como Administrador. Reinicie o PC depois.

setlocal
net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

set FALHAS=0
call :ap /deletevalue useplatformclock
call :ap /set disabledynamictick yes
call :ap /set useplatformtick yes
call :ap /timeout 0
call :ap /set nx optout
call :ap /set bootux disabled
call :ap /set bootmenupolicy standard
call :ap /set hypervisorlaunchtype off
call :ap /set tpmbootentropy ForceDisable
call :ap /set quietboot yes
call :ap /set {globalsettings} custom:16000067 true
call :ap /set {globalsettings} custom:16000069 true
call :ap /set {globalsettings} custom:16000068 true
call :ap /set linearaddress57 OptOut
call :ap /set firstmegabytepolicy UseAll
call :ap /set avoidlowmemory 0x8000000
call :ap /set allowedinmemorysettings 0x0
call :ap /set isolatedcontext No
call :ap /set vsmlaunchtype Off
call :ap /set vm No
call :ap /set configaccesspolicy Default
call :ap /set MSI Default
call :ap /set usephysicaldestination No
call :ap /set usefirmwarepcisettings No

if %FALHAS% gtr 0 echo %FALHAS% opcao(oes) nao suportada(s) nesta versao do Windows foi(ram) ignorada(s).
echo Concluido. Reinicie o computador para aplicar.
exit /b 0

:ap
bcdedit %* >nul 2>&1
if errorlevel 1 (
    set /a FALHAS+=1
    echo Ignorado: bcdedit %*
)
exit /b 0
