@echo off
rem Social Studio Video Engine - one-click launcher.
rem Double-click this file, then use the page that opens in your browser.
title Social Studio Video Engine
rem If the panel is already running, just open the page instead of starting a second copy.
powershell -NoProfile -Command "$c=New-Object Net.Sockets.TcpClient; try{$c.Connect('127.0.0.1',8189); exit 0}catch{exit 1}finally{$c.Close()}"
if %errorlevel%==0 (
  start "" "http://127.0.0.1:8189"
  exit /b
)
start "" "http://127.0.0.1:8189"
"D:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe" "D:\SocialStudioAI\VideoEngine\engine_server.py"
pause