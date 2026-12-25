'use strict';
const choose = document.getElementById('choose');
const review = window.wrongCodeImageReview;
const notice = document.getElementById('imageReviewNotice');
let pending;

function reset() {
  if (pending) pending.abort();
  pending = null;
  review.setDocument(null);
  document.querySelectorAll('.pos input').forEach(input => { input.value = ''; });
}
function warn(message) {
  notice.textContent = message;
  notice.hidden = false;
  choose.value = '';
}

choose.onchange = () => {
  const file = choose.files[0];
  reset();
  if (!file) return;
  if (!/\.(png|jpe?g)$/i.test(file.name) || !file.size || file.size > 32 * 1024 ** 2) {
    warn('Choose a PNG or JPEG up to 32 MiB.');
    return;
  }
  const reader = pending = new FileReader();
  reader.onerror = () => { if (reader === pending) warn('Could not read this image.'); };
  reader.onload = () => {
    if (reader !== pending) return;
    pending = null;
    review.setDocument({name: file.name, content_base64: reader.result.split(',')[1]});
    const open = document.getElementById('openImageReview');
    open.click();
    open.hidden = true;
    choose.value = '';
  };
  reader.readAsDataURL(file);
};
document.getElementById('closeImageReview').addEventListener('click', () => {
  reset();
  choose.value = '';
  choose.focus();
});
reset();
