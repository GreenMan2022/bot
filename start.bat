@echo off
echo Запуск CarPoolBot...
python main.py
if errorlevel 1 (
    echo.
    echo Бот завершился с ошибкой!
    echo.
)
pause