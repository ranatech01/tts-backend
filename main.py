from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import edge_tts
import tempfile
import base64
import os

app = FastAPI()

# Allow WordPress to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"status": "Active", "message": "Miss Tricker Python TTS is Running!"}


@app.post("/generate")
async def generate_tts(text: str = Form(...), voice: str = Form(...)):
    if not text:
        raise HTTPException(status_code=400, detail="No text provided")

    try:
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            temp_filename = fp.name

        # Generate Audio using Edge TTS
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(temp_filename)

        # Convert to Base64 (taaki direct play ho sake)
        with open(temp_filename, "rb") as audio_file:
            audio_bytes = audio_file.read()
            base64_audio = base64.b64encode(audio_bytes).decode("utf-8")

        # Clean up
        os.remove(temp_filename)

        return {
            "status": "success",
            "audio_url": f"data:audio/mp3;base64,{base64_audio}"
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}