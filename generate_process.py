import os
import time
import subprocess
from config import ELEVENLABS_API_KEY

# Only import ElevenLabs functions if API key is present
if ELEVENLABS_API_KEY and ELEVENLABS_API_KEY != "YOUR_API_KEY":
    from text_to_audio import text_to_speech_file
else:
    text_to_speech_file = None


def text_to_audio(folder):
    """Generate audio.mp3 using ElevenLabs if API key exists."""
    audio_path = f"user_uploads/{folder}/audio.mp3"

    # If audio already uploaded manually, skip generation
    if os.path.exists(audio_path):
        print(f"Audio already uploaded for {folder}, skipping ElevenLabs.")
        return

    # If no API key, skip generation
    if not ELEVENLABS_API_KEY or ELEVENLABS_API_KEY == "YOUR_API_KEY":
        print(f"No ElevenLabs API key for {folder}, cannot generate audio. Please upload audio manually.")
        return

    # Generate audio using ElevenLabs
    with open(f"user_uploads/{folder}/desc.txt") as f:
        text = f.read()
    print(text, folder)
    text_to_speech_file(text, folder)


def create_reel(folder):
    folder_path = f"user_uploads/{folder}"
    audio_path = f"{folder_path}/audio.mp3"
    input_txt = f"{folder_path}/input.txt"
    output_path = f"static/reels/{folder}.mp4"

    # If audio file does not exist, ffmpeg will fail
    if not os.path.exists(audio_path):
        print(f"No audio file found for {folder}. Skipping reel creation.")
        return

    command = f'''ffmpeg -f concat -safe 0 -i "{input_txt}" -i "{audio_path}" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" -c:v libx264 -c:a aac -shortest -r 30 -pix_fmt yuv420p "{output_path}"'''
    subprocess.run(command, shell=True, check=True)
    print("Reel created:", output_path)


if __name__ == "__main__":
    while True:
        print("Processing queue...")
        with open("done.txt", "r") as f:
            done_folders = f.readlines()

        done_folders = [f.strip() for f in done_folders]
        folders = os.listdir("user_uploads")

        for folder in folders:
            if folder not in done_folders:
                text_to_audio(folder)   # Will generate audio only if API key is set and no audio uploaded
                create_reel(folder)     # Combine images/videos with audio.mp3
                with open("done.txt", "a") as f:
                    f.write(folder + "\n")

        time.sleep(4)
