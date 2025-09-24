from flask import Flask, render_template, request, send_file, after_this_request
import yt_dlp
import os
import re

app = Flask(__name__)
DOWNLOAD_FOLDER = 'downloads'
app.config['DOWNLOAD_FOLDER'] = DOWNLOAD_FOLDER

# Crear directorio de descargas si no existe
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

def sanitize_filename(filename):
    # Eliminar caracteres no permitidos en nombres de archivo
    return re.sub(r'[<>:"/\\|?*]', '', filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    url = request.form['url']
    download_type = request.form.get('type', 'audio')
    quality = request.form.get('quality', '360')
    ffmpeg_location = r'C:\ffmpeg\bin\ffmpeg.exe'  # Cambia esta ruta si es necesario

    if download_type == 'audio':
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(app.config['DOWNLOAD_FOLDER'], '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True,
            'noplaylist': True,
            'extractaudio': True,
            'no_warnings': True,
            'ffmpeg_location': ffmpeg_location,
        }
    else:  # video
        # Selección de calidad
        format_map = {
            '360': 'bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/mp4',
            '480': 'bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/mp4',
            '720': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/mp4',
            '1080': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/mp4',
        }
        video_format = format_map.get(quality, format_map['360'])
        ydl_opts = {
            'format': video_format,
            'outtmpl': os.path.join(app.config['DOWNLOAD_FOLDER'], '%(title)s.%(ext)s'),
            'quiet': True,
            'noplaylist': True,
            'no_warnings': True,
            'ffmpeg_location': ffmpeg_location,
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            filename = ydl.prepare_filename(info)
            ydl.download([url])

            if download_type == 'audio':
                ext = '.mp3'
            else:
                ext = '.mp4'
            final_filename = os.path.splitext(filename)[0] + ext
            sanitized_filename = sanitize_filename(os.path.basename(final_filename))
            full_path = os.path.join(app.config['DOWNLOAD_FOLDER'], sanitized_filename)

            @after_this_request
            def remove_file(response):
                try:
                    os.remove(full_path)
                except Exception as error:
                    app.logger.error("Error removing file", error)
                return response

            return send_file(full_path, as_attachment=True, download_name=sanitized_filename)

    except Exception as e:
        return f"Error: {str(e)}", 400

if __name__ == '__main__':
    app.run(debug=True)
