let video = document.getElementById('video');
let canvas = document.getElementById('canvas');
let captureBtn = document.getElementById('captureBtn');
let startCameraBtn = document.getElementById('startCamera');
let retakeBtn = document.getElementById('retakeBtn');
let preview = document.getElementById('preview');
let capturedImageDiv = document.getElementById('capturedImage');
let faceImageInput = document.getElementById('face_image');
let stream = null;

if (startCameraBtn) {
    startCameraBtn.addEventListener('click', startCamera);
}

if (captureBtn) {
    captureBtn.addEventListener('click', captureImage);
}

if (retakeBtn) {
    retakeBtn.addEventListener('click', retakeImage);
}

function startCamera() {
    navigator.mediaDevices.getUserMedia({ 
        video: { 
            width: 320, 
            height: 240,
            facingMode: 'user'
        } 
    })
    .then(function(mediaStream) {
        stream = mediaStream;
        video.srcObject = stream;
        video.style.display = 'block';
        capturedImageDiv.style.display = 'none';
        captureBtn.disabled = false;
        startCameraBtn.style.display = 'none';
        retakeBtn.style.display = 'none';
    })
    .catch(function(err) {
        alert('Error accessing camera: ' + err.message + '\n\nPlease ensure you have granted camera permissions.');
        console.error('Camera error:', err);
    });
}

function captureImage() {
    if (!stream) {
        alert('Please start the camera first.');
        return;
    }
    
    let context = canvas.getContext('2d');
    context.drawImage(video, 0, 0, 320, 240);
    
    let imageData = canvas.toDataURL('image/jpeg', 0.8);
    
    preview.src = imageData;
    faceImageInput.value = imageData;
    
    video.style.display = 'none';
    capturedImageDiv.style.display = 'block';
    captureBtn.disabled = true;
    retakeBtn.style.display = 'inline-block';
    
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
}

function retakeImage() {
    faceImageInput.value = '';
    preview.src = '';
    capturedImageDiv.style.display = 'none';
    retakeBtn.style.display = 'none';
    startCameraBtn.style.display = 'inline-block';
    captureBtn.disabled = true;
    
    startCamera();
}

window.addEventListener('beforeunload', function() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
});
