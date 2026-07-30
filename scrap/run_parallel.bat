@echo off
REM Lanca 3 workers do scraper em janelas separadas (scrape paralelo).
REM Uso: dê dois cliques neste arquivo, OU rode  run_parallel.bat  no cmd/PowerShell.
REM Cada janela pega uma fatia disjunta e escreve no seu proprio arquivo (parteXde3).
REM Ao terminarem todas, rode:  .venv\Scripts\python.exe src\scrapping\chaves_na_mao\merge_parts.py

setlocal
cd /d "%~dp0"
set PY=.venv\Scripts\python.exe
set SCRIPT=src\scrapping\chaves_na_mao\scraper.py

start "scrape 0/3" cmd /k "%PY% %SCRIPT% --shard 0/3"
start "scrape 1/3" cmd /k "%PY% %SCRIPT% --shard 1/3"
start "scrape 2/3" cmd /k "%PY% %SCRIPT% --shard 2/3"

echo.
echo Tres janelas foram abertas (shards 0, 1 e 2 de 3).
echo Quando as tres terminarem (ou voce der Ctrl+C em cada uma), funda com:
echo    %PY% src\scrapping\chaves_na_mao\merge_parts.py
echo.
pause
