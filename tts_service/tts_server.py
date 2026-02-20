import asyncio
import io
from typing import Optional
import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from edge_tts.src import edge_tts as edge_tts

from text_cleaner import clean_for_tts


class AudioStreamRequest(BaseModel):
    text: str
    voice: str
    rate: Optional[str] = "-5%"
    pitch: Optional[str] = "-10Hz"
    volume: Optional[str] = "+100%"
    stream: bool = False


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _tts_bytes(text: str, voice: str, rate: str, pitch: str, volume: str) -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch, volume=volume)
    buffer = bytearray()
    try:
        async for message in communicate.stream():
            if message["type"] == "audio":
                buffer.extend(message["data"])
    except Exception as e:
        print(f"[TTS] Streaming error: {e}")
    return bytes(buffer)


async def _tts_stream(text: str, voice: str, rate: str, pitch: str, volume: str):
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch, volume=volume)
    try:
        async for message in communicate.stream():
            if message["type"] == "audio":
                yield message["data"]
    except Exception as e:
        print(f"[TTS] Streaming error: {e}")



def _defaults(rate, pitch, volume):
    return rate or "-5%", pitch or "-10Hz", volume or "+100%"


@app.get("/audio_stream")
async def audio_stream_get(
    request: Request,
    # lang: Optional[str] = Query(None),
    text: str = Query(),
    voice: str = Query("hi-IN-MadhurNeural"),
    rate: Optional[str] = Query(None),
    pitch: Optional[str] = Query(None),
    volume: Optional[str] = Query(None),
    stream: bool = Query(True),
):
    
    rate, pitch, volume = _defaults(rate, pitch, volume)
    print("=============Text: ", text)
    cleaned_text = clean_for_tts(text)
    print("=============Cleaned Text: ", cleaned_text)
    cleaned = cleaned_text

    if stream:
        return StreamingResponse(
            _tts_stream(cleaned, voice, rate, pitch, volume),
            media_type="audio/mpeg"
        )
    audio_data = await _tts_bytes(cleaned, voice, rate, pitch, volume)
    return Response(content=audio_data, media_type="audio/mpeg")


@app.post("/tts_download_file")
async def tts_download_file(request: Request, body: AudioStreamRequest):
    rate, pitch, volume = _defaults(body.rate, body.pitch, body.volume)
    cleaned = clean_for_tts(body.text)
    if body.stream:
        return StreamingResponse(
            _tts_stream(cleaned, body.voice, rate, pitch, volume),
            media_type="audio/mpeg"
        )
    audio_data = await _tts_bytes(cleaned, body.voice, rate, pitch, volume)
    return StreamingResponse(
        io.BytesIO(audio_data),
        media_type="audio/mpeg",
        headers={"Content-Disposition": "attachment; filename=audio.mp3"}
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8009)