import os
import time
import wave
from google import genai
from google.genai import types

def wave_file(filename, pcm, channels=1, rate=24000, sample_width=2):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(rate)
        wf.writeframes(pcm)
    print(f"[+] WAV file updated: {len(pcm)} bytes.")

# --- CONFIG ---
client = genai.Client(api_key="    ")
input_file = "input.txt"
folder_path = r"    "
final_name = os.path.join(folder_path, "000_speech.wav") 

last_modified_time = 0
print("DIAGNOSTIC DUET ONLINE: Monitoring for symptoms...")

while True:
    try:
        current_modified_time = os.path.getmtime(input_file)
        
        if current_modified_time != last_modified_time:
            print("\n[+] Symptoms detected. Initiating consultation...")
            
            with open(input_file, "r", encoding="utf-8") as f:
                user_prompt = f.read().strip()
                
            if user_prompt:
                # 1. GENERATE A LONGER SCRIPT
                script_response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"""
                    Write an 8-line intense medical argument between two AI subroutines about: "{user_prompt}"
                    
                    - Reason: Calm, clinical, dismisses fear with logic.
                    - Panic: Fast-paced, terrified, catastrophizing the symptoms, using a Swedish-English syntax that emphasizes the emotional distress.

                    Format exactly like this:
                    Reason: [text]
                    Panic: [text]
                    """
                )
                generated_script = script_response.text.strip()
                print(f"\n-- SCRIPT --\n{generated_script}\n------------")
                
                # 2. GENERATE THE DUAL-VOICE AUDIO
              
                print("[+] Synthesizing voices...")
                tts_response = client.models.generate_content(
                    model="gemini-2.5-flash-preview-tts",
                    contents=f"Please perform this dialogue:\n{generated_script}",
                    config=types.GenerateContentConfig(
                        response_modalities=["AUDIO"], 
                        speech_config=types.SpeechConfig(
                            multi_speaker_voice_config=types.MultiSpeakerVoiceConfig(
                                speaker_voice_configs=[
                                    types.SpeakerVoiceConfig(
                                        speaker='Reason',
                                        voice_config=types.VoiceConfig(
                                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name='Zephyr')
                                        )
                                    ),
                                    types.SpeakerVoiceConfig(
                                        speaker='Panic',
                                        voice_config=types.VoiceConfig(
                                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name='Kore')
                                        )
                                    ),
                                ]
                            )
                        )
                    )
                )
                
                # 3. EXTRACT AND SAVE
                audio_data = None
                for part in tts_response.candidates[0].content.parts:
                    if part.inline_data:
                        audio_data = part.inline_data.data
                        break
                
                if audio_data:
                    if os.path.exists(final_name):
                        try: os.remove(final_name)
                        except: pass
                    wave_file(final_name, audio_data)
                    print("[+] Audio ready for TouchDesigner.")
                else:
                    print("[-] Error: No audio data in response.")
            
            last_modified_time = current_modified_time

    except Exception as e:
        print(f"System Error: {e}")
        if "429" in str(e):
            time.sleep(60)
            
    time.sleep(2)