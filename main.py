import sounddevice as sd
import numpy as np
import tempfile, wave, os, base64
from openai import OpenAI

client = OpenAI()

SAMPLE_RATE = 16000
CHUNK_SECONDS = 6  # 可調整：越小反應越快，但容易切斷句子（建議 4–8）
DEVICE_NAME = "BlackHole 2ch"

def find_device():
    for i, d in enumerate(sd.query_devices()):
        if DEVICE_NAME in d['name'] and d['max_input_channels'] > 0:
            return i
    raise RuntimeError(f"找不到 {DEVICE_NAME}，請確認 BlackHole 已安裝並在 Audio MIDI Setup 設定好 Multi-Output Device")

def record_chunk(device_id):
    audio = sd.rec(
        int(CHUNK_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype='float32',
        device=device_id
    )
    sd.wait()
    return audio

def audio_to_base64(audio):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp_path = f.name
    with wave.open(tmp_path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())
    with open(tmp_path, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    os.unlink(tmp_path)
    return b64

def transcribe_and_translate(b64_audio):
    resp = client.chat.completions.create(
        model="gpt-4o-audio-preview",
        modalities=["text"],
        messages=[
            {
                "role": "system",
                "content": "你是即時口譯助理。先輸出英文原文，換行後輸出繁體中文翻譯。格式：\n原文：...\n翻譯：..."
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_audio",
                        "input_audio": {"data": b64_audio, "format": "wav"}
                    }
                ]
            }
        ]
    )
    return resp.choices[0].message.content.strip()

def main():
    device_id = find_device()
    print(f"✅ 開始監聽（每 {CHUNK_SECONDS} 秒處理一次）")
    print("─" * 50)
    while True:
        audio = record_chunk(device_id)
        # 靜音偵測：跳過音量太小的片段
        if np.abs(audio).mean() < 0.002:
            continue
        b64 = audio_to_base64(audio)
        result = transcribe_and_translate(b64)
        print(result)
        print("─" * 50)

if __name__ == "__main__":
    main()
