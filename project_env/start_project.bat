@echo off
start "Backend" cmd /k "cd /d %~dp0 && python app.py"
start "Frontend" cmd /k "cd /d %~dp0..\my_vue_app && npm run serve"
