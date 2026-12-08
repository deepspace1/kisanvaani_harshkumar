"""Reproducible synthetic voice check; does not substitute for human recordings."""

import argparse
import json
import shutil
import subprocess
import time
from pathlib import Path

import httpx

SAMPLES = {
    "en": "What is the soybean price in Indore today?",
    "hi": "इंदौर मंडी में आज सोयाबीन का भाव क्या है?",
    "mr": "लासलगाव बाजारात आज कांद्याला काय भाव आहे?",
    "te": "వరంగల్ మార్కెట్‌లో ఈరోజు పత్తి ధర ఎంత?",
    "ta": "தஞ்சாவூர் சந்தையில் இன்று நெல் விலை என்ன?",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8080")
    parser.add_argument("--voice-source", choices=["espeak", "edge"], default="espeak")
    args = parser.parse_args()
    output = Path("evaluation/audio")
    output.mkdir(parents=True, exist_ok=True)
    records = []
    client = httpx.Client(base_url=args.url, timeout=50)
    client.post("/api/login", json={"identity": "F0001"}).raise_for_status()
    for language, question in SAMPLES.items():
        identity = {
            "en": "F0001",
            "hi": "F0001",
            "mr": "F0012",
            "te": "F0023",
            "ta": "F0033",
        }[language]
        client.post("/api/login", json={"identity": identity}).raise_for_status()
        path = output / f"{language}-question.wav"
        command = ["espeak-ng", "-v", language, "-s", "145", "--stdout", "--stdin"]
        if args.voice_source == "edge":
            import asyncio

            import edge_tts

            voice = {
                "en": "en-US-AriaNeural",
                "hi": "hi-IN-SwaraNeural",
                "mr": "mr-IN-AarohiNeural",
                "te": "te-IN-ShrutiNeural",
                "ta": "ta-IN-PallaviNeural",
            }[language]
            path = output / f"{language}-question-edge.mp3"
            asyncio.run(edge_tts.Communicate(question, voice).save(str(path)))
            audio = path.read_bytes()
        elif shutil.which("espeak-ng"):
            audio = subprocess.run(
                command,
                input=question.encode(),
                capture_output=True,
                timeout=20,
                check=True,
            ).stdout
        else:
            audio = subprocess.run(
                ["docker", "compose", "exec", "-T", "speech", *command],
                input=question.encode(),
                capture_output=True,
                timeout=25,
                check=True,
            ).stdout
        path.write_bytes(audio)
        start = time.monotonic()
        response = client.post(
            "/api/transcribe",
            files={
                "file": (
                    path.name,
                    audio,
                    "audio/mpeg" if args.voice_source == "edge" else "audio/wav",
                )
            },
            data={"language": language},
        )
        record = {
            "language": language,
            "identity": identity,
            "input_source": f"synthetic {args.voice_source} TTS, not a human recording",
            "question": question,
            "audio": str(path),
            "status_code": response.status_code,
            "elapsed_seconds": round(time.monotonic() - start, 2),
            "stt": response.json(),
            "native_speaker_review": "unverified",
        }
        if response.status_code == 200:
            transcript = response.json()["text"]
            answer = client.post(
                "/api/chat", json={"question": transcript, "language": language}
            )
            record["response_status"] = answer.status_code
            if answer.status_code == 200:
                record["answer"] = answer.json()
                spoken = client.post(
                    "/api/speak", json={"message_id": answer.json()["id"]}
                )
                record["tts_status_code"] = spoken.status_code
                if spoken.status_code == 200:
                    suffix = (
                        "mp3"
                        if "mpeg" in spoken.headers.get("content-type", "")
                        else "wav"
                    )
                    answer_path = (
                        output / f"{language}-answer-{args.voice_source}.{suffix}"
                    )
                    answer_path.write_bytes(spoken.content)
                    record["answer_audio"] = str(answer_path)
        records.append(record)
        print(language, json.dumps(record, ensure_ascii=False), flush=True)
    Path(f"evaluation/voice-results-{args.voice_source}.json").write_text(
        json.dumps(
            {
                "notice": "Synthetic pipeline test, not native-speaker or real-farmer accuracy evidence",
                "results": records,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
