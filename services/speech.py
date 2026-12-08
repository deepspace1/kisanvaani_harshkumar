"""Local speech and photo capability service. No browser-provided advice is spoken."""

import asyncio
import csv
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading
import wave
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

from services.security import require_internal

Image.MAX_IMAGE_PIXELS = 20_000_000
app = FastAPI(
    title="KisanVaani speech and image service",
    dependencies=[Depends(require_internal)],
)
model_lock = threading.Lock()
LANGS = {"en", "hi", "mr", "te", "ta", "hi-en"}
VOICES = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural",
    "mr": "mr-IN-AarohiNeural",
    "te": "te-IN-ShrutiNeural",
    "ta": "ta-IN-PallaviNeural",
    "hi-en": "hi-IN-SwaraNeural",
}
RETAKE = {
    "en": (
        "Please retake the photo in better light.",
        "Please retake a clear, sharp photo with the leaf in focus.",
    ),
    "hi": ("अच्छी रोशनी में फोटो फिर लें।", "पत्ती पर फोकस करके साफ फोटो फिर लें।"),
    "mr": ("चांगल्या प्रकाशात पुन्हा फोटो घ्या.", "पानावर लक्ष केंद्रित करून स्पष्ट फोटो पुन्हा घ्या."),
    "te": ("మంచి వెలుతురులో మళ్లీ ఫోటో తీయండి.", "ఆకు స్పష్టంగా కనిపించేలా మళ్లీ ఫోటో తీయండి."),
    "ta": (
        "நல்ல வெளிச்சத்தில் மீண்டும் படம் எடுக்கவும்.",
        "இலை தெளிவாக தெரியும்படி மீண்டும் படம் எடுக்கவும்.",
    ),
}
ESCALATE = {
    "en": "A photo alone cannot confirm this disease. I am sending it to a crop expert. Do not spray based on this image.",
    "hi": "सिर्फ फोटो से बीमारी की पुष्टि नहीं हो सकती। इसे फसल विशेषज्ञ को भेज रहा हूँ। इस फोटो के आधार पर छिड़काव न करें।",
    "mr": "फक्त फोटोवरून रोगाची खात्री करता येत नाही. हा प्रश्न पीक तज्ज्ञाकडे पाठवत आहे. या फोटोवरून फवारणी करू नका.",
    "te": "ఫోటోతో మాత్రమే వ్యాధిని నిర్ధారించలేము. పంట నిపుణుడికి పంపుతున్నాను. ఈ చిత్రం ఆధారంగా పిచికారీ చేయవద్దు.",
    "ta": "படத்தை மட்டும் வைத்து நோயை உறுதிப்படுத்த முடியாது. பயிர் நிபுணருக்கு அனுப்புகிறேன். இந்த படத்தின் அடிப்படையில் தெளிக்க வேண்டாம்.",
}


def decode_image(data):
    if not data or len(data) > 10 * 1024 * 1024:
        raise ValueError("Image must be within ten megabytes")
    try:
        image = Image.open(io.BytesIO(data))
        if image.width * image.height > 20_000_000 or min(image.size) < 16:
            raise ValueError("Image dimensions unsupported")
        image.load()
        return image.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Upload a decodable JPEG, PNG or WebP image") from exc


def image_quality(data):
    image = decode_image(data)
    a = np.asarray(image.convert("L"), dtype=np.float32)
    lap = -4 * a[1:-1, 1:-1] + a[2:, 1:-1] + a[:-2, 1:-1] + a[1:-1, 2:] + a[1:-1, :-2]
    brightness, sharpness = float(a.mean()), float(lap.var())
    reason = "dark" if brightness < 40 else "blurry" if sharpness < 5 else None
    return {
        "ok": reason is None,
        "reason": reason,
        "brightness": brightness,
        "sharpness": sharpness,
    }


def transcript_script_ok(text, language):
    words = text.casefold().split()
    if len(words) >= 6 and Counter(words).most_common(1)[0][1] / len(words) > 0.6:
        return False
    if language in ("en", "hi-en"):
        return any(c.isalpha() for c in text)
    ranges = {
        "hi": (0x0900, 0x097F),
        "mr": (0x0900, 0x097F),
        "te": (0x0C00, 0x0C7F),
        "ta": (0x0B80, 0x0BFF),
    }
    start, end = ranges[language]
    letters = [c for c in text if c.isalpha()]
    return (
        bool(letters)
        and sum(start <= ord(c) <= end for c in letters) / len(letters) >= 0.2
    )


@lru_cache(maxsize=6)
def speech_vocabulary(language):
    path = (
        Path(
            os.getenv(
                "DATA_DIR",
                Path(__file__).resolve().parents[1] / "data/kisanvaani-data-pack",
            )
        )
        / "structured/glossary.csv"
    )
    with path.open(encoding="utf-8-sig") as stream:
        terms = [
            row["term"]
            for row in csv.DictReader(stream)
            if row["language"] == ("hi" if language == "hi-en" else language)
        ]
    return " ".join(terms)[:1000]


@lru_cache(maxsize=1)
def whisper():
    from faster_whisper import WhisperModel

    return WhisperModel(
        os.getenv("WHISPER_MODEL", "small"),
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
        download_root=os.getenv("MODEL_CACHE", "models"),
    )


@lru_cache(maxsize=1)
def vision_model():
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download

    cache = os.getenv("MODEL_CACHE", "models")
    repo = "Xenova/resnet-18"
    model = hf_hub_download(repo, "onnx/model_quantized.onnx", cache_dir=cache)
    config = json.loads(
        Path(hf_hub_download(repo, "config.json", cache_dir=cache)).read_text()
    )
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    return ort.InferenceSession(
        model, sess_options=options, providers=["CPUExecutionProvider"]
    ), config


def classify_image(data):
    session, config = vision_model()
    image = decode_image(data).resize((224, 224))
    array = np.asarray(image, dtype=np.float32) / 255
    array = (array - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array(
        [0.229, 0.224, 0.225], dtype=np.float32
    )
    array = np.transpose(array, (2, 0, 1))[None]
    logits = session.run(None, {session.get_inputs()[0].name: array})[0][0]
    prob = np.exp(logits - logits.max())
    prob /= prob.sum()
    idx = int(prob.argmax())
    return {
        "model": "Xenova/resnet-18 ONNX int8",
        "status": "executed",
        "label": config["id2label"].get(str(idx), str(idx)),
        "confidence": float(prob[idx]),
        "limitation": "ImageNet object model, not validated for crop disease; diagnosis requires expert",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "tts": "local espeak" if shutil.which("espeak-ng") else "unavailable",
        "stt": "faster-whisper " + os.getenv("WHISPER_MODEL", "small"),
        "photo": "quality checks plus non-diagnostic ResNet; expert handoff",
    }


@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...), language: str = Form("en")):
    if language not in LANGS:
        raise HTTPException(400, "Unsupported language")
    data = await file.read(10 * 1024 * 1024 + 1)
    if not data or len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "Record audio within ten megabytes")
    # ffmpeg validates duration and media content; caller-supplied file names are ignored.
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / "input"
        source.write_bytes(data)
        target = Path(temp) / "audio.wav"
        try:
            probe = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(source),
                ],
                capture_output=True,
                timeout=5,
                check=True,
            )
            duration = float(probe.stdout)
            if duration > 60 or duration <= 0:
                raise HTTPException(400, "Keep recordings within one minute")
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(source),
                    "-ar",
                    "16000",
                    "-ac",
                    "1",
                    str(target),
                ],
                capture_output=True,
                timeout=10,
                check=True,
            )

            with wave.open(str(target), "rb") as wav:
                audio = (
                    np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(
                        np.float32
                    )
                    / 32768.0
                )

            def infer():
                with model_lock:
                    segments, _info = whisper().transcribe(
                        audio,
                        language="hi" if language == "hi-en" else language,
                        beam_size=3,
                        temperature=0.0,
                        max_new_tokens=128,
                        initial_prompt=speech_vocabulary(language),
                        condition_on_previous_text=False,
                        vad_filter=True,
                    )
                    return " ".join(s.text.strip() for s in segments).strip()

            text = await asyncio.wait_for(asyncio.to_thread(infer), timeout=35)
        except HTTPException:
            raise
        except (subprocess.SubprocessError, ValueError):
            raise HTTPException(
                400, "Audio could not be decoded; try recording again"
            ) from None
        except Exception:
            raise HTTPException(
                503,
                "Transcription unavailable; type your question or retry after model download",
            ) from None
    if not text or not transcript_script_ok(text, language):
        raise HTTPException(
            400, "Speech was not clear; speak closer or type your question"
        )
    return {
        "text": text,
        "language": language,
        "model": "faster-whisper/" + os.getenv("WHISPER_MODEL", "small"),
    }


class Speech(BaseModel):
    text: str = Field(min_length=1, max_length=6000)
    language: str


@app.post("/speak")
async def speak(body: Speech):
    if body.language not in LANGS:
        raise HTTPException(400, "Unsupported speech language")
    fallback = False
    if os.getenv("TTS_PROVIDER", "edge") == "edge":
        import edge_tts

        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "speech.mp3"
            try:
                await asyncio.wait_for(
                    edge_tts.Communicate(body.text, VOICES[body.language]).save(
                        str(target)
                    ),
                    timeout=25,
                )
                return Response(
                    target.read_bytes(),
                    media_type="audio/mpeg",
                    headers={"X-TTS-Provider": "edge"},
                )
            except Exception:
                # Same selected language, disclosed through response metadata.
                # Offline synthetic records never depend on the network voice.
                fallback = True
    binary = shutil.which("espeak-ng")
    if not binary:
        raise HTTPException(
            503, "Local voice unavailable; run the Docker speech service"
        )
    try:
        voice = "hi" if body.language == "hi-en" else body.language
        result = await asyncio.to_thread(
            subprocess.run,
            [binary, "-v", voice, "-s", "145", "--stdout", "--stdin"],
            input=body.text.encode(),
            capture_output=True,
            timeout=20,
            check=True,
        )
        return Response(
            result.stdout,
            media_type="audio/wav",
            headers={
                "X-TTS-Provider": "espeak",
                "X-TTS-Fallback": str(fallback).lower(),
            },
        )
    except subprocess.SubprocessError:
        raise HTTPException(
            503, "Speech generation failed; approved text remains available"
        ) from None


@app.post("/photo")
async def photo(file: UploadFile = File(...), language: str = Form("en")):
    if language not in LANGS:
        raise HTTPException(400, "Unsupported language")
    data = await file.read(10 * 1024 * 1024 + 1)
    try:
        quality = image_quality(data)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from None
    result = {
        "language": language,
        "sources": [],
        "agents": ["crop_health", "safety"],
        "facts": [],
        "domain": "crop_health",
    }
    if not quality["ok"]:
        result.update(
            text=RETAKE.get(language, RETAKE["en"])[
                0 if quality["reason"] == "dark" else 1
            ],
            outcome="ask_retake",
            quality=quality,
        )
        return result
    try:
        model = await asyncio.wait_for(
            asyncio.to_thread(classify_image, data), timeout=35
        )
    except Exception:
        model = {
            "model": "Xenova/resnet-18 ONNX int8",
            "status": "unavailable",
            "limitation": "Model download/inference failed; expert review required",
        }
    result.update(
        text=ESCALATE.get(language, ESCALATE["en"]),
        outcome="escalate",
        escalation_reason="Photo diagnosis needs crop expert",
        model=model,
        quality=quality,
    )
    return result
