@echo off
setlocal
for %%I in ("%~dp0..\..\..\..") do set "LLM_ROOT=%%~fI"

rem Qwen4 35B A3B GSQ-RCO IQ3_XXS (ISTA-DASLab GGUF), served by Strata's strata-q4-lite engine (official GGUF build).
rem Text and pictures (mmproj-BF16.gguf, read on the CPU by strata-vision), 524288 tokens of context.
rem Reasoning follows each request's reasoning_effort (off, low, high or xhigh; medium is read as high, none as off); the default is high.
rem The run config beside this file holds the engine arguments (model, context, K/V cache, DFlash2 drafter); its paths are absolute under D:\LLM.
set "STRATA_ROOT=%LLM_ROOT%\runtimes\strata\0.2.29"
set "TERMINAL=%STRATA_ROOT%\appdata\Local\Strata\terminal\0.1.77"
set "PYTHON=%TERMINAL%\python\python.exe"
set "SERVER_SCRIPT=%TERMINAL%\serve\server.py"
set "ENGINE_CONFIG=%~dp0vision-512k.json"

rem Strata finds its engine component, settings and state through these folders; they stay inside its runtime folder.
set "LOCALAPPDATA=%STRATA_ROOT%\appdata\Local"
set "APPDATA=%STRATA_ROOT%\appdata\Roaming"
set "STRATA_DATA_DIR=%STRATA_ROOT%\appdata\Local\Strata"
set "STRATA_SETTINGS_FILE=%STRATA_ROOT%\appdata\Roaming\Strata\settings.json"
set "STRATA_HOME=%STRATA_ROOT%\home"

rem Network: listens on all interfaces; private trusted network only, no authentication.
set "NETWORK_ARGS=--host 0.0.0.0 --port 8080"

if not exist "%LLM_ROOT%\logs\strata" mkdir "%LLM_ROOT%\logs\strata"
pushd "%TERMINAL%"
"%PYTHON%" "%SERVER_SCRIPT%" --engine strata --config "%ENGINE_CONFIG%" %NETWORK_ARGS%
set "EXIT_CODE=%ERRORLEVEL%"
popd
endlocal & exit /b %EXIT_CODE%
