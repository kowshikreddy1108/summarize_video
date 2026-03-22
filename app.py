
#####    SUMMARIZE THE TEXT THAT IS GIVEN IN THE PDF(.txt,.pdf) upto ((68))

# from flask import Flask, render_template, request
# from transformers import pipeline
# from PyPDF2 import PdfReader
# from io import BytesIO

# app = Flask(__name__)

# # Initialize summarizer once
# summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

# def read_pdf(file):
#     """Extract text from PDF file"""
#     pdf_bytes = file.read()
#     pdf_file = BytesIO(pdf_bytes)
#     reader = PdfReader(pdf_file)
#     text = ""
#     for page in reader.pages:
#         text += page.extract_text()
#     return text

# def read_txt(file):
#     """Read text file"""
#     text = file.read().decode("utf-8")
#     return text

# def summarize_text(text):
#     """Summarize text using Hugging Face"""
#     summary = summarizer(text, max_length=150, min_length=40, do_sample=False)
#     return summary[0]['summary_text']

# @app.route("/", methods=["GET", "POST"])
# def index():
#     summary = None
#     error = None

#     if request.method == "POST":
#         if "file" not in request.files:
#             error = "No file part in request"
#             return render_template("index.html", error=error)

#         file = request.files["file"]
#         if file.filename == "":
#             error = "No file selected"
#             return render_template("index.html", error=error)

#         # Determine file type
#         if file.filename.endswith(".pdf"):
#             text = read_pdf(file)
#         elif file.filename.endswith(".txt"):
#             text = read_txt(file)
#         else:
#             error = "Only PDF or TXT files are allowed"
#             return render_template("index.html", error=error)

#         if text.strip() == "":
#             error = "The uploaded file contains no readable text"
#         else:
#             summary = summarize_text(text)

#     return render_template("index.html", summary=summary, error=error)

# if __name__ == "__main__":
#     app.run(debug=True)


###Summarize the files which we give AUDIO(FROM 71 TO 130) AS THE INPUT##

# from flask import Flask, render_template, request
# import os
# import whisper
# from transformers import pipeline
# from PyPDF2 import PdfReader

# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'uploads'

# # Load models once
# whisper_model = whisper.load_model("base")
# summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

# # ---------------- AUDIO → TEXT ----------------
# def audio_to_text(file_path):
#     result = whisper_model.transcribe(file_path)
#     return result["text"]

# # ---------------- TEXT → SUMMARY ----------------
# def summarize_text(text):
#     if len(text) < 50:
#         return text

#     summary = summarizer(text, max_length=130, min_length=30, do_sample=False)
#     return summary[0]['summary_text']

# # ---------------- ROUTE ----------------
# @app.route('/', methods=['GET', 'POST'])
# def index():
#     text = ""
#     summary = ""

#     if request.method == 'POST':
#         if 'audio' not in request.files:
#             return "No file uploaded"

#         file = request.files['audio']

#         if file.filename == '':
#             return "No selected file"

#         # Ensure uploads folder exists
#         if not os.path.exists(app.config['UPLOAD_FOLDER']):
#             os.makedirs(app.config['UPLOAD_FOLDER'])

#         # Save file
#         file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
#         file.save(file_path)

#         print("Saved file at:", file_path)

#         # Process file (MP3, WAV, MP4 all work)
#         text = audio_to_text(file_path)
#         summary = summarize_text(text)

#     return render_template('index.html', text=text, summary=summary)

# # ---------------- RUN ----------------
# if __name__ == '__main__':
#     app.run(debug=True)



##summarize the text by the YTUBE Audio #####(upto 226)
from flask import Flask, render_template, request
import os
import shutil
import tempfile

import whisper
import yt_dlp
from transformers import pipeline

app = Flask(__name__)

# Lazy loading models
whisper_model = None
summarizer = None


def get_whisper():
    global whisper_model
    if whisper_model is None:
        whisper_model = whisper.load_model("tiny")  # FAST version
    return whisper_model


def get_summarizer():
    global summarizer
    if summarizer is None:
        summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
    return summarizer


def download_audio(url):
    temp_dir = tempfile.mkdtemp()
    output_template = os.path.join(temp_dir, "audio.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "noplaylist": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "128",  # reduced quality for speed
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    audio_path = os.path.join(temp_dir, "audio.mp3")
    return audio_path, temp_dir


def transcribe(audio_path):
    model = get_whisper()
    result = model.transcribe(audio_path)
    return result["text"]


def summarize(text):
    if not text.strip():
        return "No speech detected."

    # LIMIT TEXT SIZE → HUGE SPEED IMPROVEMENT
    text = " ".join(text.split()[:300])  # only first 300 words

    summarizer_model = get_summarizer()
    result = summarizer_model(
        text,
        max_length=100,
        min_length=30,
        do_sample=False
    )
    return result[0]["summary_text"]


@app.route("/", methods=["GET", "POST"])
def index():
    text = ""
    summary = ""
    error = ""

    if request.method == "POST":
        url = request.form.get("youtube_url", "").strip()

        if not url:
            return render_template("index.html", error="Enter a YouTube URL")

        temp_dir = None

        try:
            audio_path, temp_dir = download_audio(url)
            text = transcribe(audio_path)
            summary = summarize(text)

        except Exception as e:
            error = str(e)

        finally:
            if temp_dir and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)

    return render_template("index.html", text=text, summary=summary, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)