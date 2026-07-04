from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agent import AutonomousAgent
import uvicorn
from pathlib import Path

app = FastAPI(title="Autonomous Agent API")

app.mount("/static", StaticFiles(directory="static"), name="static")

class AgentRequest(BaseModel):
    request: str

class AgentResponse(BaseModel):
    plan: list
    results: list
    reflection: str
    document_path: str

@app.post("/agent", response_model=AgentResponse)
async def run_agent(req: AgentRequest):
    try:
        agent = AutonomousAgent(model="llama3.2")
        result = agent.run(req.request)
        return AgentResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = Path("outputs") / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename
    )

@app.get("/")
async def root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)