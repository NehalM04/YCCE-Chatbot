@echo off
cd /d "C:\Users\LOQ\Desktop\Projects\Chatbot"
start /B .\venv\Scripts\python.exe -m uvicorn main:app --port 8000 > server.log 2>&1
exit
