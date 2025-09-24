document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('downloadForm');
    const status = document.getElementById('status');
    const error = document.getElementById('error');
    const typeSelect = document.getElementById('typeSelect');
    const qualitySelect = document.getElementById('qualitySelect');
    const urlInput = document.getElementById('urlInput');

    // Mostrar/ocultar selector de calidad según tipo
    typeSelect.addEventListener('change', function() {
        if (typeSelect.value === 'video') {
            qualitySelect.classList.remove('hidden');
        } else {
            qualitySelect.classList.add('hidden');
        }
    });

    form.addEventListener('submit', function(e) {
        e.preventDefault();

        const url = urlInput.value.trim();
        const type = typeSelect.value;
        const quality = qualitySelect.value;

        // Validar URL de YouTube
        if (!isValidYouTubeUrl(url)) {
            showError();
            return;
        }

        // Mostrar estado de carga (loader animado)
        status.classList.remove('hidden');
        error.classList.add('hidden');

        // Enviar solicitud al servidor
        fetch('/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                'url': url,
                'type': type,
                'quality': type === 'video' ? quality : ''
            })
        })
        .then(response => {
            status.classList.add('hidden');

            if (response.ok) {
                return response.blob().then(blob => {
                    // Crear enlace de descarga
                    const downloadUrl = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = downloadUrl;
                    a.download = type === 'audio' ? 'musica.mp3' : 'video.mp4';
                    document.body.appendChild(a);
                    a.click();
                    a.remove();
                    window.URL.revokeObjectURL(downloadUrl);

                    // Limpiar formulario
                    urlInput.value = '';
                });
            } else {
                return response.text().then(text => {
                    throw new Error(text);
                });
            }
        })
        .catch(err => {
            console.error('Error:', err);
            showError();
        });
    });

    function isValidYouTubeUrl(url) {
        const pattern = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.?be)\/.+$/;
        return pattern.test(url);
    }

    function showError() {
        error.classList.remove('hidden');
        status.classList.add('hidden');
    }
});