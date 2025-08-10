const startBtn = document.getElementById('startBtn');
const stopBtn  = document.getElementById('stopBtn');
const videoImg = document.getElementById('video-stream');
const confSlider = document.getElementById('confSlider');
const confVal = document.getElementById('confVal');

startBtn.addEventListener('click', () => {
  // simply reload image stream
  videoImg.src = "/video_feed?" + new Date().getTime();
  startBtn.classList.add('btn-success');
});

stopBtn.addEventListener('click', async () => {
  try {
    await fetch('/stop');
    videoImg.src = '';
  } catch (e) {
    console.error(e);
  }
});

confSlider.addEventListener('input', () => {
  confVal.innerText = confSlider.value;
  // NOTE: the backend param is not wired live in this simple template.
});
