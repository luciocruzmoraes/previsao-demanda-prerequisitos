@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"
title Atualizar previsão de demanda
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
  set "ERRO=Falta o ambiente Python. Siga a seção Como reproduzir do README."
  goto :falhou
)
for /f "delims=" %%b in ('git branch --show-current') do set "RAMO=%%b"
if not "!RAMO!"=="main" (
  set "ERRO=O repositório não está na branch main."
  goto :falhou
)

echo [1/4] Regravando os números da tela em React...
"%PY%" interface-web\preparar_dados.py <nul
if errorlevel 1 (
  set "ERRO=Não consegui gerar os números."
  goto :falhou
)

echo.
echo [2/4] Rodando os testes...
"%PY%" -m pytest -q testes <nul
if errorlevel 1 (
  set "ERRO=Um teste falhou."
  goto :falhou
)

echo.
echo [3/4] Compilando a tela...
pushd interface-web
if not exist node_modules call npm ci --no-fund --no-audit <nul
call npm run build <nul
set "RESULTADO=!errorlevel!"
popd
if not "!RESULTADO!"=="0" (
  set "ERRO=A tela não compilou."
  goto :falhou
)

echo.
echo [4/4] Conferindo o que mudou...
git fetch -q origin main
if errorlevel 1 (
  set "ERRO=Não consegui falar com o GitHub."
  goto :falhou
)
for /f %%n in ('git rev-list --count HEAD..origin/main') do set "ATRAS=%%n"
if not "!ATRAS!"=="0" (
  set "ERRO=O GitHub tem mudanças que não estão neste computador. Rode git pull antes."
  goto :falhou
)
set "MUDOU="
for /f "delims=" %%a in ('git status --porcelain') do set "MUDOU=1"
for /f %%n in ('git rev-list --count origin/main..HEAD') do set "PENDENTES=%%n"
if not defined MUDOU if "!PENDENTES!"=="0" (
  echo Nada mudou. O GitHub já está atualizado.
  goto :fim
)

echo.
echo Vai para o GitHub, em um repositório PÚBLICO:
if defined MUDOU git status --short -uall
if not "!PENDENTES!"=="0" git log --oneline origin/main..HEAD
echo.
set "RESPOSTA="
set /p "RESPOSTA=Enviar? Digite S para sim: "
if /i not "!RESPOSTA!"=="S" (
  echo Nada foi enviado. As mudanças continuam neste computador.
  goto :fim
)

if defined MUDOU (
  set "MENSAGEM=Atualiza os resultados e a interface"
  set /p "MENSAGEM=Descreva a mudança (Enter usa o texto padrão): "
  set "MENSAGEM=!MENSAGEM:"=!"
  git add -A
  git commit -q -m "!MENSAGEM!"
  if errorlevel 1 (
    set "ERRO=O commit falhou."
    goto :falhou
  )
)
git push origin main
if errorlevel 1 (
  set "ERRO=O envio falhou. O commit ficou salvo; rode este arquivo de novo."
  goto :falhou
)
echo.
echo Enviado. O GitHub leva alguns minutos para atualizar a página.

:fim
echo.
pause
exit /b 0

:falhou
echo.
echo PAROU: !ERRO!
echo Nada foi enviado ao GitHub.
echo.
pause
exit /b 1
