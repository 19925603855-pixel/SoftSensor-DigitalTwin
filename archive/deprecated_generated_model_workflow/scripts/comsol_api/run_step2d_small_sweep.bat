@echo off
setlocal

set "PROJECT_ROOT=%~dp0..\.."
set "COMSOL_BATCH=C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe"
set "COMSOL_COMPILE=C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe"
set "JAVA_SOURCE=%~dp0SoftSensorSmallSweep.java"
set "CLASS_FILE=%~dp0SoftSensorSmallSweep.class"
set "CLASS_STATUS_FILE=%~dp0SoftSensorSmallSweep.class.status"
set "REPORT_DIR=%PROJECT_ROOT%\outputs\reports"
set "STDOUT_LOG=%REPORT_DIR%\step2d_small_sweep_stdout.txt"
set "STDERR_LOG=%REPORT_DIR%\step2d_small_sweep_stderr.txt"
set "MODEL_OUTPUT=%PROJECT_ROOT%\comsol\generated_small_sweep_representative.mph"

if not exist "%REPORT_DIR%" mkdir "%REPORT_DIR%"
> "%STDOUT_LOG%" echo Step 2D corrected COMSOL Java API small sweep
> "%STDERR_LOG%" echo Step 2D stderr log

if not exist "%COMSOL_BATCH%" (
    >> "%STDERR_LOG%" echo COMSOL batch executable not found: "%COMSOL_BATCH%"
    exit /b 2
)

if not exist "%COMSOL_COMPILE%" (
    >> "%STDERR_LOG%" echo COMSOL Java compiler not found: "%COMSOL_COMPILE%"
    exit /b 3
)

if not exist "%JAVA_SOURCE%" (
    >> "%STDERR_LOG%" echo Java model source not found: "%JAVA_SOURCE%"
    exit /b 4
)

>> "%STDOUT_LOG%" echo COMSOL batch executable: "%COMSOL_BATCH%"
>> "%STDOUT_LOG%" echo COMSOL compiler executable: "%COMSOL_COMPILE%"
>> "%STDOUT_LOG%" echo Java source: "%JAVA_SOURCE%"
>> "%STDOUT_LOG%" echo.
>> "%STDOUT_LOG%" echo Compiling corrected small-sweep Java API source.
"%COMSOL_COMPILE%" "%JAVA_SOURCE%" >> "%STDOUT_LOG%" 2>> "%STDERR_LOG%"
set "COMPILE_RC=%ERRORLEVEL%"
>> "%STDOUT_LOG%" echo Compiler return code: %COMPILE_RC%
if not "%COMPILE_RC%"=="0" (
    >> "%STDERR_LOG%" echo Compilation failed; COMSOL small sweep was not run.
    exit /b %COMPILE_RC%
)

if not exist "%CLASS_FILE%" (
    >> "%STDERR_LOG%" echo Compilation returned success but class file was not found: "%CLASS_FILE%"
    exit /b 5
)

cd /d "%PROJECT_ROOT%"
>> "%STDOUT_LOG%" echo.
>> "%STDOUT_LOG%" echo Running corrected 8-case small sweep through COMSOL batch.
>> "%STDOUT_LOG%" echo Command: "%COMSOL_BATCH%" -inputfile "%CLASS_FILE%" -outputfile "%MODEL_OUTPUT%"
"%COMSOL_BATCH%" -inputfile "%CLASS_FILE%" -outputfile "%MODEL_OUTPUT%" >> "%STDOUT_LOG%" 2>> "%STDERR_LOG%"
set "RUN_RC=%ERRORLEVEL%"
>> "%STDOUT_LOG%" echo COMSOL batch return code: %RUN_RC%
del /q "%CLASS_FILE%" >nul 2>&1
del /q "%CLASS_STATUS_FILE%" >nul 2>&1
exit /b %RUN_RC%
