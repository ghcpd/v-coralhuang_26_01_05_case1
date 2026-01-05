@echo off
REM Run unit tests using the standard library test discovery.
python -m unittest discover -v
if %ERRORLEVEL% NEQ 0 exit /b %ERRORLEVEL%
exit /b 0
