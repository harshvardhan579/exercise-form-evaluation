from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
import shutil, tempfile, uvicorn
from video_processor import process_video

app = FastAPI()

@app.post("/analyze/")
async def analyze(exercise: str = Form(...), file: UploadFile = File(...)):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    shutil.copyfileobj(file.file, tmp)
    tmp.close()
    res = process_video(tmp.name, exercise)
    return JSONResponse(res)

@app.get("/history/")
def history():
    from db import SessionLocal, SessionRecord
    db = SessionLocal()
    records = db.query(SessionRecord).order_by(SessionRecord.timestamp.desc()).all()
    db.close()
    return [
        {'exercise': r.exercise, 'min_angle': r.min_angle, 'torso_angle': r.torso_angle,
         'feedback': r.feedback, 'timestamp': r.timestamp.isoformat()}
        for r in records
    ]

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
