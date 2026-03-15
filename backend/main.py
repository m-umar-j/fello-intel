import sys
import os
import json
import asyncio
from fastapi import FastAPI, BackgroundTasks, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
app = FastAPI(title="Fello IQ API")

# Adding the src directory to path 
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "fello_crew", "src"))
from fello_crew.crew import FelloAccountIntelligenceCrew
from backend.utils import FelloUtils
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")

if os.path.exists(frontend_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        # This allows React Router to handle deep links
        return FileResponse(os.path.join(frontend_path, "index.html"))
# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalysisRequest(BaseModel):
    input_data: Optional[str] = ""
    activity_signals: str = "No recent activity recorded."
    domain: Optional[str] = ""

@app.get("/health")
def health_check():
    return {"status": "operational"}

@app.post("/analyze")
async def analyze_account(request: AnalysisRequest):
    # Determine the primary identifier for the Crew 
    # If input_data is empty, use domain as the primary signal
    primary_signal = request.input_data if request.input_data else request.domain
    inputs = {
        "input_data": primary_signal,
        "activity_signals": request.activity_signals,
        "domain": request.domain if request.domain else "" 
    }
    print(inputs)
    
    crew_instance = FelloAccountIntelligenceCrew().crew()
    # Using to_thread to keep the FastAPI event loop responsive 
    result = await asyncio.to_thread(crew_instance.kickoff, inputs=inputs)
    
    return result.pydantic 

@app.post("/analyze-stream")
async def analyze_account_stream(request: AnalysisRequest):
    # Use whichever identifier is strongest: IP or Domain
    primary_signal = request.input_data if request.input_data else request.domain
    
    # These keys MUST match what crew.py expects in its .kickoff()
    inputs = {
        "input_data": primary_signal,
        "domain": request.domain,
        "activity_signals": request.activity_signals
    }

    async def event_generator():
        # 1. Show the user we are starting
        yield f"data: {json.dumps({'message': f'Initializing research for {primary_signal}...'})}\n\n"
        
        # 2. Run the CrewAI task
        crew_instance = FelloAccountIntelligenceCrew().crew()
        
        # We run this in a thread so it doesn't block the stream
        task = asyncio.to_thread(crew_instance.kickoff, inputs=inputs)
        
        yield f"data: {json.dumps({'message': 'Agents dispatched to Apollo and News sources...'})}\n\n"
        await asyncio.sleep(1)
        
        try:
            result = await task
            # Send the final structured result back to the UI
            yield f"data: {json.dumps({'message': 'COMPLETE', 'result': result.pydantic.dict()})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'message': f'ERROR: {str(e)}'})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/generate-report")
async def generate_report(data: Dict):
    """Generates the PDF bytes with endpoint-level debugging."""
    try:
        pdf_bytes = FelloUtils.generate_pdf_report(data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=Fello_Report_{data.get('company_name', 'Account')}.pdf",
                "Access-Control-Expose-Headers": "Content-Disposition" # Helps frontend see filename
            }
        )
    except Exception as e:
        # Return the actual error message so the frontend doesn't just get a generic 500
        raise HTTPException(status_code=500, detail=f"PDF Server Error: {str(e)}")

@app.post("/sync-sheets")
async def sync_sheets(data: Dict, background_tasks: BackgroundTasks):
    """
    Separate intentional endpoint for Google Sheets sync.
    Triggered by a specific button on the frontend.
    """
    # We still use background_tasks so the UI can show "Syncing..." 
    # and immediately confirm without waiting for the Google API.
    background_tasks.add_task(FelloUtils.sync_to_google_sheets, data)
    return {"message": "Sync initiated successfully"}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)