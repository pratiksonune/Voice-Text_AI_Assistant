from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel
import tempfile
from contextlib import asynccontextmanager
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_size = "large-v3"
    app.state.model = WhisperModel(model_size, device="cuda", compute_type="float16")
    print("==========>>>>>>>>>Model loaded")
    yield

app = FastAPI(lifespan=lifespan)


@app.post("/transcribe")
async def transcribe_audio(request: Request,
                            audio: UploadFile = File(...),
                            ):


    try:
        # audio_bytes = await request.body()
        audio_bytes = await audio.read()

        # Save bytes to temporary WAV file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        model = request.app.state.model

        segments, info = model.transcribe(
            tmp_path,
            beam_size=5,
            no_speech_threshold=0.25
        )

        result = {
            "detected_language": info.language,
            "language_probability": info.language_probability,
            "segments": [
                {
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text
                }
                for segment in segments
            ]
        }

        return JSONResponse(content=result)

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8007)