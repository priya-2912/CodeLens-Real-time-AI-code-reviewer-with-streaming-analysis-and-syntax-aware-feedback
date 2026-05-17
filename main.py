from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.websockets import WebSocketDisconnect
from reviewer import stream_review
import uvicorn

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

@app.websocket("/ws/review")
async def review(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            code = data.get("code", "")
            language = data.get("language", "python")
            print(f"DEBUG: received review request for language={language}")
            async for chunk in stream_review(code, language):
                print(f"DEBUG: sending chunk: {repr(chunk[:30])}")
                await websocket.send_text(chunk)
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        await websocket.send_text(f"Error: {str(e)}")
        await websocket.send_text("##DONE##")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)