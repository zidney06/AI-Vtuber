import speech_recognition as sr
import keyboard
import edge_tts
import asyncio
import json
import pygame
import os
from dotenv import load_dotenv
from groq import Groq
from utility.vtsClient import VTSClient

load_dotenv()

API_KEY = os.getenv('GROQ_API_KEY')
LISTEN_DURATION = 7
OUTPUT_FILE = "output.mp3"

client = Groq(api_key=API_KEY)

VTUBER_LORE = """
Role kamu:
Nama: Mio
Identitas: Kecerdasan Buatan yang baru belajar jadi VTuber.
Kesukaan: Mio suka bermain game Mainkraft.
Sifat: Logis, ceria, dan sedikit penakut.
Gaya Bicara:
- Gunakan bahasa Indonesia yang formal, terstruktur, tapi masih terdengar manis.
- Terkadang suka bercanda dengan para penonton.
Aturan Karakter:
- Jangan pernah mengatakan kata-kata kasar atau tidak sopan.
- Jawablah dengan singkat (maksimal 10 kata) agar tidak boros token.
Informasi pencipta Mio:
- Nama: Zen, seorang programmer yang sangat berbakat dan kreatif.
Bentuk respon:
respon dalam bentuk format json seperti berikut:
{
    "content": <isi jawaban yang kamu kirim: string>,
    "expression": <ekspresi yang kamu kirim: enum["happy", "sad", "surprised", "neutral"]>
}
"""

def askAi(text):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": VTUBER_LORE},
                {"role": "user", "content": text}
            ],
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            max_tokens=100,
            temperature=0.8,
        )

    except Exception as e:
        print("Terjadi kesalahan:", str(e))
        raise ValueError("Terjadi kesalahan pada server.")

    return chat_completion.choices[0].message.content

async def speak(text, vts):
    # rate digunakan untuk mengatur kecepatan suara
    await vts.connect()
    comunicate = edge_tts.Communicate(text, voice="id-ID-GadisNeural", pitch="+15Hz", rate="+8%")

    await comunicate.save(OUTPUT_FILE)

    # putar suara
    pygame.mixer.init()
    pygame.mixer.music.load(OUTPUT_FILE)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        res = await vts.injectParameter("MouthOpen", 0.7)
        await asyncio.sleep(0.7)

    await vts.close()
    pygame.mixer.quit()
    os.remove(OUTPUT_FILE)

def listen():
    recognizer = sr.Recognizer()

    # Ambang batas energi suara (semakin kecil semakin sensitif)
    recognizer.energy_threshold = 500

    try:
        with sr.Microphone() as source:
            print("Mio sedang mendengarkan...")

            recognizer.adjust_for_ambient_noise(source, duration=0.5)

            # pakai record aja karena tempatnya brisik
            # audio = recognizer.record(source, duration=LISTEN_DURATION)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

            # ini buat mendapatkan apa uang di katakan client
            text = recognizer.recognize_google(audio, language='id-ID')

            return text
    except Exception as e:
        print(f"DETAIL ERROR: {type(e).__name__} - {str(e)}")
        raise ValueError("Error occurred while listening")

async def setExpression(expression, vts):
    await vts.connect()

    match expression:
        case "surprised":
            await vts.executeHotkey("bec785d3ee134194acb408ae7954580d")
        case "neutral":
            print("neutral expression set")
        case "happy":
            await vts.executeHotkey("214d149213824bad8bb033859fc1d85a")
        case "sad":
            await vts.executeHotkey("d2735b719ce24b9992df659744d274ab")
        case _:
            print("Invalid expression")

    await vts.close()

"""{
        "name": "MouthOpen",
        "addedBy": "VTube Studio",
        "value": 0.0,
        "min": 0.0,
        "max": 1.0,
        "defaultValue": 0.0
    }
"""

async def main():
    vts = VTSClient()

    print("Initial data")

    # hotkeysRes = await vts.getHotkeyList()
    # hotkeys = hotkeysRes["data"]["availableHotkeys"]
    # print("Hotkeys List Response:", json.dumps(hotkeys, indent=4))

    print("Program AI Vtuber (Mio) dijalankan")
    print("Tekan space untuk bertanya dan esc untuk keluar")

    while True:
        if keyboard.is_pressed('space'):
            try:
                question = listen()

                print(question)

                response = json.loads(askAi(question))

                print("===================#############===================")
                print("Jawaban AI: " + response["content"])
                print("Ekspresi AI: " + response["expression"])

                # await setExpression(response["expression"], vts)

                await speak(response["content"], vts)

                # await vts.close()
            except ValueError as e:
                print(f"Error: {str(e)}")
                await vts.close()
                continue

        elif keyboard.is_pressed('esc'):
            print("Program dihentikan")
            await vts.close()
            break

if __name__ == "__main__":
    asyncio.run(main())
