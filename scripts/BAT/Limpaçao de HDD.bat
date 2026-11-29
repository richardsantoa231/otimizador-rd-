@echo off
:inicio
echo.
echo Que tipo de disco voce deseja limpar?
echo 1: HDD
echo.
echo.

set /p menu=: 

if "%menu%"=="1" goto HDD

:HDD
fsutil behavior set disableLastAccess 2
fsutil behavior set disable8dot3 0
start https://www.instagram.com/junio_s3/
exit
