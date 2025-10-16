// Very small client to POST an image and show the annotated result
window.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('upload-form');
    const fileInput = document.getElementById('image-file');
    const result = document.getElementById('result');


    form.addEventListener('submit', async(e) => {
        e.preventDefault();
        const file = fileInput.files[0];
        if (!file) return alert('Pick an image');
        const fd = new FormData();
        fd.append('image', file);


        result.innerText = 'Uploading...';


        const resp = await fetch('/ai_assistant/api/detect/', {
            method: 'POST',
            body: fd,
        });
        if (!resp.ok) {
            result.innerText = 'Error: ' + resp.statusText;
            return;
        }
        const data = await resp.json();
        result.innerHTML = '';
        const img = new Image();
        img.src = 'data:image/png;base64,' + data.annotated_image_b64;
        result.appendChild(img);
        const pre = document.createElement('pre');
        pre.innerText = JSON.stringify(data.detections, null, 2);
        result.appendChild(pre);
    });
});