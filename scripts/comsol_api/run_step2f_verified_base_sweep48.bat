@echo off
setlocal

set "PROJECT_ROOT=%~dp0..\.."
set "COMSOL_BATCH=C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe"
set "COMSOL_COMPILE=C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe"
set "JAVA_SOURCE=%~dp0RunVerifiedBaseSweep48.java"
set "CLASS_FILE=%~dp0RunVerifiedBaseSweep48.class"
set "CLASS_STATUS_FILE=%~dp0RunVerifiedBaseSweep48.class.status"
set "BASE_MODEL=%PROJECT_ROOT%\comsol\base_model_verified.mph"
set "REPORT_DIR=%PROJECT_ROOT%\outputs\reports"
set "RUNTIME_ROOT=%PROJECT_ROOT%\outputs\comsol_runtime"
set "PREFS_DIR=%RUNTIME_ROOT%\prefs"
set "RECOVERY_DIR=%RUNTIME_ROOT%\recoveries"
set "TMP_DIR=%RUNTIME_ROOT%\tmp"
set "DATA_DIR=%RUNTIME_ROOT%\data"
set "CONFIGURATION_DIR=%RUNTIME_ROOT%\configuration"
set "STDOUT_LOG=%REPORT_DIR%\step2f_verified_base_sweep48_stdout.txt"
set "STDERR_LOG=%REPORT_DIR%\step2f_verified_base_sweep48_stderr.txt"
set "MODEL_OUTPUT=%PROJECT_ROOT%\comsol\verified_base_sweep48_representative_output.mph"

if not exist "%REPORT_DIR%" mkdir "%REPORT_DIR%"
if not exist "%RUNTIME_ROOT%" mkdir "%RUNTIME_ROOT%"
if not exist "%PREFS_DIR%" mkdir "%PREFS_DIR%"
if not exist "%RECOVERY_DIR%" mkdir "%RECOVERY_DIR%"
if not exist "%TMP_DIR%" mkdir "%TMP_DIR%"
if not exist "%DATA_DIR%" mkdir "%DATA_DIR%"
if not exist "%CONFIGURATION_DIR%" mkdir "%CONFIGURATION_DIR%"
> "%STDOUT_LOG%" echo Step 2F verified-base-model 48-case sweep
> "%STDERR_LOG%" echo Step 2F stderr log

if not exist "%COMSOL_BATCH%" (
    >> "%STDERR_LOG%" echo COMSOL batch executable not found: "%COMSOL_BATCH%"
    exit /b 2
)

if not exist "%COMSOL_COMPILE%" (
    >> "%STDERR_LOG%" echo COMSOL Java compiler not found: "%COMSOL_COMPILE%"
    exit /b 3
)

if not exist "%JAVA_SOURCE%" (
    >> "%STDERR_LOG%" echo Java source not found: "%JAVA_SOURCE%"
    exit /b 4
)

if not exist "%BASE_MODEL%" (
    >> "%STDERR_LOG%" echo Verified base model not found: "%BASE_MODEL%"
    exit /b 5
)

>> "%STDOUT_LOG%" echo COMSOL batch executable: "%COMSOL_BATCH%"
>> "%STDOUT_LOG%" echo COMSOL compiler executable: "%COMSOL_COMPILE%"
>> "%STDOUT_LOG%" echo Java source: "%JAVA_SOURCE%"
>> "%STDOUT_LOG%" echo Verified base model: "%BASE_MODEL%"
>> "%STDOUT_LOG%" echo COMSOL preferences directory: "%PREFS_DIR%"
>> "%STDOUT_LOG%" echo COMSOL recovery directory: "%RECOVERY_DIR%"
>> "%STDOUT_LOG%" echo COMSOL tmp directory: "%TMP_DIR%"
>> "%STDOUT_LOG%" echo COMSOL data directory: "%DATA_DIR%"
>> "%STDOUT_LOG%" echo COMSOL configuration directory: "%CONFIGURATION_DIR%"
>> "%STDOUT_LOG%" echo COMSOL runtime model copy: "%DATA_DIR%\user\base_model_verified.mph"
>> "%STDOUT_LOG%" echo.
>> "%STDOUT_LOG%" echo Compiling verified-base-model 48-case sweep Java source.
"%COMSOL_COMPILE%" "%JAVA_SOURCE%" >> "%STDOUT_LOG%" 2>> "%STDERR_LOG%"
set "COMPILE_RC=%ERRORLEVEL%"
>> "%STDOUT_LOG%" echo Compiler return code: %COMPILE_RC%
if not "%COMPILE_RC%"=="0" (
    >> "%STDERR_LOG%" echo Compilation failed; verified-base-model sweep was not run.
    exit /b %COMPILE_RC%
)

if not exist "%CLASS_FILE%" (
    >> "%STDERR_LOG%" echo Compilation returned success but class file was not found: "%CLASS_FILE%"
    exit /b 6
)

cd /d "%PROJECT_ROOT%"
>> "%STDOUT_LOG%" echo.
>> "%STDOUT_LOG%" echo Running 48-case verified-base-model sweep through COMSOL batch.
>> "%STDOUT_LOG%" echo Command: "%COMSOL_BATCH%" -prefsdir "%PREFS_DIR%" -recoverydir "%RECOVERY_DIR%" -tmpdir "%TMP_DIR%" -data "%DATA_DIR%" -configuration "%CONFIGURATION_DIR%" -inputfile "%CLASS_FILE%" -outputfile "%MODEL_OUTPUT%"
"%COMSOL_BATCH%" -prefsdir "%PREFS_DIR%" -recoverydir "%RECOVERY_DIR%" -tmpdir "%TMP_DIR%" -data "%DATA_DIR%" -configuration "%CONFIGURATION_DIR%" -inputfile "%CLASS_FILE%" -outputfile "%MODEL_OUTPUT%" >> "%STDOUT_LOG%" 2>> "%STDERR_LOG%"
set "RUN_RC=%ERRORLEVEL%"
>> "%STDOUT_LOG%" echo COMSOL batch return code: %RUN_RC%
del /q "%CLASS_FILE%" >nul 2>&1
del /q "%CLASS_STATUS_FILE%" >nul 2>&1
exit /b %RUN_RC%
