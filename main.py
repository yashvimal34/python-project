from flask import Flask, render_template, request, redirect, url_for
import uuid
from werkzeug.utils import secure_filename
import os
import subprocess

UPLOAD_FOLDER = 'user_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp3', 'wav', 'ogg', 'm4a'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def create_reel(folder):
    """
    Combines uploaded files and audio into a reel using ffmpeg.
    """
    input_txt = os.path.join(folder, "input.txt")
    audio_file = os.path.join(folder, "audio.mp3")
    output_file = os.path.join("static", "reels", f"{os.path.basename(folder)}.mp4")

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    command = [
        "ffmpeg",
        "-f", "concat",
        "-safe", "0",
        "-i", input_txt,
    ]

    if os.path.exists(audio_file):
        command += ["-i", audio_file]

    command += [
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        "-r", "30",
        "-pix_fmt", "yuv420p",
        output_file
    ]

    subprocess.run(command, check=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    myid = uuid.uuid1()
    if request.method == "POST":
        rec_id = request.form.get("uuid")
        desc = request.form.get("text")
        folder_path = os.path.join(app.config['UPLOAD_FOLDER'], rec_id)
        os.makedirs(folder_path, exist_ok=True)

        input_files = []

        # ---- FIX: handle multiple images ----
        uploaded_files = request.files.getlist("files")
        for file in uploaded_files:
            if file and file.filename != "":
                # use a unique filename to avoid overwriting
                filename = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
                file.save(os.path.join(folder_path, filename))
                input_files.append(filename)

        # Handle optional audio file separately
        audio_file = request.files.get("audio_file")
        if audio_file and audio_file.filename != "":
            audio_dest = os.path.join(folder_path, "audio.mp3")
            audio_file.save(audio_dest)

        # Save description
        with open(os.path.join(folder_path, "desc.txt"), "w") as f:
            f.write(desc or "")

        # Create input.txt for ffmpeg
        input_txt_path = os.path.join(folder_path, "input.txt")
        with open(input_txt_path, "w") as f:
            for fl in input_files:
                f.write(f"file '{fl}'\n")
                f.write("duration 1\n")

        # Generate reel
        create_reel(folder_path)

        # Redirect to gallery
        return redirect(url_for("gallery"))

    return render_template("create.html", myid=myid)


@app.route("/gallery")
def gallery():
    reels = os.listdir("static/reels")
    return render_template("gallery.html", reels=reels)


@app.route("/delete_reel/<filename>", methods=["POST"])
def delete_reel(filename):
    """
    Deletes a reel video file from static/reels.
    """
    file_path = os.path.join("static", "reels", filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return redirect(url_for("gallery"))


if __name__ == "__main__":
    app.run(debug=True)
