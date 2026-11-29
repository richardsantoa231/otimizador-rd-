@echo off
REM LIMPEZA TOTAL DO SISTEMA: temporarios do Windows, logs antigos e cache dos navegadores.
REM Original: DEXX TV.
REM Corrigido: caminhos com espaco (ex.: usuario "1155 ALIENADA") quebravam os comandos e
REM nada era apagado; removidos comandos do Windows XP/9x (deltree, Config~1, WIN386.SWP)
REM e a recriacao das pastas Temp/Prefetch.
REM ATENCAO: fecha Edge, Firefox, Vivaldi, Brave e Chrome sem avisar. Precisa de Administrador.

net session >nul 2>&1
if errorlevel 1 (
    echo Execute este script como Administrador. 1>&2
    exit /b 1
)

REM ******************** WINDOWS ********************
del /s /f /q "%SystemRoot%\Temp\*.*" >nul 2>&1
for /d %%D in ("%SystemRoot%\Temp\*") do rd /s /q "%%D" >nul 2>&1
del /s /f /q "%TEMP%\*.*" >nul 2>&1
for /d %%D in ("%TEMP%\*") do rd /s /q "%%D" >nul 2>&1

REM Logs do Windows
del /q "%SystemRoot%\Logs\CBS\*.log" >nul 2>&1
del /q "%SystemRoot%\Logs\MoSetup\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Panther\*.log" >nul 2>&1
del /s /q "%SystemRoot%\inf\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Logs\*.log" >nul 2>&1
del /s /q "%SystemRoot%\SoftwareDistribution\*.log" >nul 2>&1
del /s /q "%SystemRoot%\Microsoft.NET\*.log" >nul 2>&1

REM Dados locais do usuario: trabalha de dentro de AppData\Local (evita problema com espacos)
pushd "%LOCALAPPDATA%" || exit /b 1
del /s /q Microsoft\Windows\WebCache\*.log >nul 2>&1
del /s /q Microsoft\Windows\SettingSync\*.log >nul 2>&1
del /s /q Microsoft\Windows\Explorer\ThumbCacheToDelete\*.tmp >nul 2>&1
del /s /q "Microsoft\Terminal Server Client\Cache\*.bin" >nul 2>&1
rmdir /q /s Microsoft\Windows\INetCache\ >nul 2>&1

REM ******************** EDGE ********************
taskkill /F /IM "msedge.exe"
del Microsoft\Edge\"User Data"\Default\Cache\data*.
del Microsoft\Edge\"User Data"\Default\Cache\f*.
del Microsoft\Edge\"User Data"\Default\Cache\index.
rmdir /q /s Microsoft\Edge\"User Data"\Default\"Service Worker"\Database\
rmdir /q /s Microsoft\Edge\"User Data"\Default\"Service Worker"\CacheStorage\
rmdir /q /s Microsoft\Edge\"User Data"\Default\"Service Worker"\ScriptCache\
rmdir /q /s Microsoft\Edge\"User Data"\Default\GPUCache\
rmdir /q /s Microsoft\Edge\"User Data"\GrShaderCache\GPUCache\
rmdir /q /s Microsoft\Edge\"User Data"\ShaderCache\GPUCache\
rmdir /q /s Microsoft\Edge\"User Data"\Default\Storage\ext\

del Microsoft\Edge\"User Data"\"Profile 1"\Cache\data*.
del Microsoft\Edge\"User Data"\"Profile 1"\Cache\f*.
del Microsoft\Edge\"User Data"\"Profile 1"\Cache\index.
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 1"\"Service Worker"\Database\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 1"\"Service Worker"\CacheStorage\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 1"\"Service Worker"\ScriptCache\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 1"\GPUCache\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 1"\Storage\ext\

del Microsoft\Edge\"User Data"\"Profile 2"\Cache\data*.
del Microsoft\Edge\"User Data"\"Profile 2"\Cache\f*.
del Microsoft\Edge\"User Data"\"Profile 2"\Cache\index.
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 2"\"Service Worker"\Database\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 2"\"Service Worker"\CacheStorage\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 2"\"Service Worker"\ScriptCache\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 2"\GPUCache\
rmdir /q /s Microsoft\Edge\"User Data"\"Profile 2"\Storage\ext\

REM ******************** FIREFOX ********************
taskkill /F /IM "firefox.exe"
REM define qual é a pasta Profile do usuário e apaga os arquivos temporários dali
set parentfolder=Mozilla\Firefox\Profiles\
for /f "tokens=*" %%a in ('"dir /b "%parentfolder%"|findstr ".*\.default-release""') do set folder=%%a
del Mozilla\Firefox\Profiles\%folder%\cache2\entries\*.
del Mozilla\Firefox\Profiles\%folder%\startupCache\*.bin
del Mozilla\Firefox\Profiles\%folder%\startupCache\*.lz*
del Mozilla\Firefox\Profiles\%folder%\cache2\index*.*
del Mozilla\Firefox\Profiles\%folder%\startupCache\*.little
del Mozilla\Firefox\Profiles\%folder%\cache2\*.log /s /q

REM ******************** VIVALDI ********************
taskkill /F /IM "vivaldi.exe"
del Vivaldi\"User Data"\Default\Cache\data*.
del Vivaldi\"User Data"\Default\Cache\f*.
del Vivaldi\"User Data"\Default\Cache\index.
rmdir /q /s Vivaldi\"User Data"\Default\"Service Worker"\Database\
rmdir /q /s Vivaldi\"User Data"\Default\"Service Worker"\CacheStorage\
rmdir /q /s Vivaldi\"User Data"\Default\"Service Worker"\ScriptCache\
rmdir /q /s Vivaldi\"User Data"\Default\GPUCache\
rmdir /q /s Vivaldi\"User Data"\GrShaderCache\GPUCache\
rmdir /q /s Vivaldi\"User Data"\ShaderCache\GPUCache\
rmdir /q /s Vivaldi\"User Data"\Default\Storage\ext\

del Vivaldi\"User Data"\"Profile 1"\Cache\data*.
del Vivaldi\"User Data"\"Profile 1"\Cache\f*.
rmdir /q /s Vivaldi\"User Data"\"Profile 1"\"Service Worker"\Database\
rmdir /q /s Vivaldi\"User Data"\"Profile 1"\"Service Worker"\CacheStorage\
rmdir /q /s Vivaldi\"User Data"\"Profile 1"\"Service Worker"\ScriptCache\
rmdir /q /s Vivaldi\"User Data"\"Profile 1"\GPUCache\
rmdir /q /s Vivaldi\"User Data"\"Profile 1"\Storage\ext\

del Vivaldi\"User Data"\"Profile 2"\Cache\data*.
del Vivaldi\"User Data"\"Profile 2"\Cache\f*.
rmdir /q /s Vivaldi\"User Data"\"Profile 2"\"Service Worker"\Database\
rmdir /q /s Vivaldi\"User Data"\"Profile 2"\"Service Worker"\CacheStorage\
rmdir /q /s Vivaldi\"User Data"\"Profile 2"\"Service Worker"\ScriptCache\
rmdir /q /s Vivaldi\"User Data"\"Profile 2"\GPUCache\
rmdir /q /s Vivaldi\"User Data"\"Profile 2"\Storage\ext\

REM ******************** BRAVE ********************
taskkill /F /IM "brave.exe"
del BraveSoftware\Brave-Browser\"User Data"\Default\Cache\data*.
del BraveSoftware\Brave-Browser\"User Data"\Default\Cache\f*.
del BraveSoftware\Brave-Browser\"User Data"\Default\Cache\index.
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\Default\"Service Worker"\Database\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\Default\"Service Worker"\CacheStorage\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\Default\"Service Worker"\ScriptCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\Default\GPUCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\GrShaderCache\GPUCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\ShaderCache\GPUCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\Default\Storage\ext\

del BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\Cache\data*.
del BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\Cache\f*.
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\"Service Worker"\Database\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\"Service Worker"\CacheStorage\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\"Service Worker"\ScriptCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\GPUCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 1"\Storage\ext\

del BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\Cache\data*.
del BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\Cache\f*.
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\"Service Worker"\Database\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\"Service Worker"\CacheStorage\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\"Service Worker"\ScriptCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\GPUCache\
rmdir /q /s BraveSoftware\Brave-Browser\"User Data"\"Profile 2"\Storage\ext\

REM ******************** CHROME ********************
taskkill /F /IM "chrome.exe"
del Google\Chrome\"User Data"\Default\Cache\data*.
del Google\Chrome\"User Data"\Default\Cache\f*.
del Google\Chrome\"User Data"\Default\Cache\index.
rmdir /q /s Google\Chrome\"User Data"\Default\"Service Worker"\Database\
rmdir /q /s Google\Chrome\"User Data"\Default\"Service Worker"\CacheStorage\
rmdir /q /s Google\Chrome\"User Data"\Default\"Service Worker"\ScriptCache\
rmdir /q /s Google\Chrome\"User Data"\Default\GPUCache\
rmdir /q /s Google\Chrome\"User Data"\GrShaderCache\GPUCache\
rmdir /q /s Google\Chrome\"User Data"\ShaderCache\GPUCache\
rmdir /q /s Google\Chrome\"User Data"\Default\Storage\ext\

del Google\Chrome\"User Data"\"Profile 1"\Cache\data*.
del Google\Chrome\"User Data"\"Profile 1"\Cache\f*.
rmdir /q /s Google\Chrome\"User Data"\"Profile 1"\"Service Worker"\Database\
rmdir /q /s Google\Chrome\"User Data"\"Profile 1"\"Service Worker"\CacheStorage\
rmdir /q /s Google\Chrome\"User Data"\"Profile 1"\"Service Worker"\ScriptCache\
rmdir /q /s Google\Chrome\"User Data"\"Profile 1"\GPUCache\
rmdir /q /s Google\Chrome\"User Data"\"Profile 1"\Storage\ext\

del Google\Chrome\"User Data"\"Profile 2"\Cache\data*.
del Google\Chrome\"User Data"\"Profile 2"\Cache\f*.
rmdir /q /s Google\Chrome\"User Data"\"Profile 2"\"Service Worker"\Database\
rmdir /q /s Google\Chrome\"User Data"\"Profile 2"\"Service Worker"\CacheStorage\
rmdir /q /s Google\Chrome\"User Data"\"Profile 2"\"Service Worker"\ScriptCache\
rmdir /q /s Google\Chrome\"User Data"\"Profile 2"\GPUCache\
rmdir /q /s Google\Chrome\"User Data"\"Profile 2"\Storage\ext\



popd
exit /b 0
