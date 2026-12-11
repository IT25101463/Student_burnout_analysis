@echo off

cd app
cd backend
if not exist venv python -m venv venv
cd ..
cd ..


start cmd /k "cd app && cd frontend && npm i &&npm run dev"
start cmd /k "cd app && cd backend && venv\\Scripts\\activate && pip install -r requirements.txt && uvicorn server:app --reload --port 8000"
exit

