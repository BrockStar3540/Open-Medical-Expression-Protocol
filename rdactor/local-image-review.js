(() => {
  'use strict';

  const element = id => document.getElementById(id);
  const canvas = element('billMaskCanvas');
  const confirmation = element('confirmImageMasks');
  const exportButton = element('downloadMaskedImage');
  const codec = '/ocr-engine/7.0.0';
  const nativeShell = window.Capacitor?.isNativePlatform?.() === true;
  const platform = window.Capacitor?.getPlatform?.();
  const androidPng = platform === 'android' ? window.wrongCodeAndroidPng : null;
  const iosPng = nativeShell && platform === 'ios' ? window.webkit?.messageHandlers?.wrongCodeMaskedPNG : null;
  const exportAvailable = !nativeShell || Boolean(androidPng || iosPng);
  const maxSide = 4096;
  const maxPixels = 8_000_000;
  const maxMasks = 128;
  let staged = null;
  let original = null;
  let generation = 0;
  let maskRevision = 0;
  let masks = [];
  let identifiers = [];
  let exceptions = [];
  let reading = false;
  const caution = document.createElement('section');
  caution.id = 'uncoveredIdentifiers';
  caution.setAttribute('aria-live', 'polite');
  caution.hidden = true;
  element('maskedImageExport').before(caution);
  let drag = null;
  let activeWorker = null;
  let engineReady = null;
  let exportPending = false;

  if (androidPng) {
    element('maskedImageExportHint').textContent =
      'The masked PNG is a new copy outside the vault. Use Android’s save picker to choose where to store it.';
    exportButton.textContent = 'Save masked PNG';
  } else if (iosPng) {
    element('maskedImageExportHint').textContent =
      'The masked PNG is a new copy outside the vault. Use the Files picker to choose where to store it.';
    exportButton.textContent = 'Save masked PNG';
  }

  function setStatus(message) {
    element('imageReviewStatus').textContent = message;
  }

  function clearReview() {
    generation += 1;
    if (activeWorker) {
      activeWorker.terminate().catch(() => {});
      activeWorker = null;
    }
    original = null;
    masks = [];
    identifiers = [];
    reading = false;
    showUncovered();
    drag = null;
    canvas.width = 0;
    canvas.height = 0;
    element('imageTextSuggestions').replaceChildren();
    element('imageTextSuggestions').hidden = true;
    element('imageReview').hidden = true;
    element('openImageReview').disabled = false;
    element('findImageText').disabled = false;
    confirmation.checked = false;
    updateExportButton();
    setStatus('');
  }

  function setDocument(record) {
    if (record === staged) return;
    clearReview();
    staged = record;
    const isImage = record && /\.(png|jpe?g)$/i.test(record.name);
    element('openImageReview').hidden = !isImage;
    element('imageReviewNotice').hidden = !record || Boolean(isImage);
    element('imageReviewNotice').textContent = record && !isImage
      ? 'Image review accepts PNG and JPEG. You can still use this document for manual bill review.'
      : '';
  }

  function readImageSize(base64) {
    const prefix = atob(base64.slice(0, 524_288));
    const bytes = Uint8Array.from(prefix, character => character.charCodeAt(0));
    const view = new DataView(bytes.buffer);
    const png = [137, 80, 78, 71, 13, 10, 26, 10];
    if (bytes.length >= 24 && png.every((value, index) => bytes[index] === value) &&
        view.getUint32(8) === 13 && view.getUint32(12) === 0x49484452) {
      return {type: 'image/png', width: view.getUint32(16), height: view.getUint32(20)};
    }
    if (bytes[0] !== 0xff || bytes[1] !== 0xd8) return null;
    let offset = 2;
    while (offset + 4 <= bytes.length && bytes[offset] === 0xff) {
      while (offset < bytes.length && bytes[offset] === 0xff) offset += 1;
      if (offset + 3 > bytes.length) break;
      const marker = bytes[offset++];
      const length = view.getUint16(offset);
      if (length < 2 || offset + length > bytes.length) break;
      if ([0xc0, 0xc1, 0xc2].includes(marker) && length >= 8) {
        return {type: 'image/jpeg', width: view.getUint16(offset + 5), height: view.getUint16(offset + 3)};
      }
      if (marker >= 0xd9 && marker <= 0xda) break;
      offset += length;
    }
    return null;
  }

  function withinPixelLimit(width, height) {
    return width > 0 && height > 0 && width <= maxSide && height <= maxSide && width * height <= maxPixels;
  }

  async function openReview() {
    if (!staged || original) return;
    const current = generation;
    element('openImageReview').disabled = true;
    element('imageReviewNotice').hidden = true;
    try {
      const base64 = staged.content_base64 ?? '';
      const size = readImageSize(base64);
      if (!size || !withinPixelLimit(size.width, size.height)) {
        throw new Error('Use a valid PNG or JPEG up to 4,096 pixels on each side and 8 megapixels, or continue reviewing the bill manually.');
      }
      const image = new Image();
      image.src = `data:${size.type};base64,${base64}`;
      await image.decode();
      if (current !== generation) return;
      if (!withinPixelLimit(image.naturalWidth, image.naturalHeight)) {
        throw new Error('This image is too large to review here. You can still review the bill manually.');
      }
      original = image;
      canvas.width = image.naturalWidth;
      canvas.height = image.naturalHeight;
      element('imageReview').hidden = false;
      element('nativeImageExportNote').hidden = exportAvailable;
      updateMaskControls();
      renderMasks();
      element('imageReviewTitle').focus();
    } catch (error) {
      if (current !== generation) return;
      const notice = element('imageReviewNotice');
      notice.textContent = error instanceof DOMException
        ? 'This image could not be opened. You can still review the bill manually.'
        : error.message;
      notice.hidden = false;
      element('openImageReview').disabled = false;
    }
  }

  function clampBox(x0, y0, x1, y1) {
    const left = Math.max(0, Math.floor(Math.min(x0, x1)));
    const top = Math.max(0, Math.floor(Math.min(y0, y1)));
    const right = Math.min(canvas.width, Math.ceil(Math.max(x0, x1)));
    const bottom = Math.min(canvas.height, Math.ceil(Math.max(y0, y1)));
    if (right <= left || bottom <= top) return null;
    return [left, top, right - left, bottom - top];
  }

  function paintImage(target, rectangles) {
    const context = target.getContext('2d', {alpha: false});
    context.fillStyle = '#fff';
    context.fillRect(0, 0, target.width, target.height);
    context.drawImage(original, 0, 0);
    context.fillStyle = '#000';
    for (const rectangle of rectangles) context.fillRect(...rectangle);
  }

  function renderMasks() {
    paintImage(canvas, masks);
    if (!drag?.box) return;
    const context = canvas.getContext('2d');
    context.strokeStyle = '#00b873';
    context.lineWidth = Math.max(2, Math.floor(canvas.width / 230));
    context.strokeRect(...drag.box);
  }

  // These checks are reminders for some English labels. They cannot verify anonymity.
  function identifierLabel(text) {
    if (/\bclaim\s*(?:[i1l]d\b|number\b|no\b|#)/i.test(text)) return 'CLAIM ID';
    if (/\bpatient\b(?!\s+(balance|payment|paid)\b)/i.test(text)) return 'PATIENT';
    if (/\b(?:member|subscriber|policy|account|record)\s*(?:[i1l]d\b|number\b|no\b|#)|\b(?:mrn|ssn)\b/i.test(text)) return 'RECORD ID';
    if (/\b(?:dob|date of birth)\b/i.test(text)) return 'BIRTH DATE';
    if (/\b(?:phone|email|e-mail|address)\b|@/i.test(text)) return 'CONTACT';
    return null;
  }

  // A partial overlap never counts. Adjacent masks can cover the same line together.
  function covered([x, y, w, h]) {
    const spans = masks.filter(([a, b, width, height]) =>
      a < x + w && a + width > x && b < y + h && b + height > y).sort((a, b) => a[0] - b[0]);
    const edges = new Set([y]);
    for (const [, b, , height] of spans) {
      if (b + height < y + h) edges.add(b + height);
    }
    // Coverage can only decrease at a mask's bottom edge.
    for (const row of edges) {
      let right = x;
      for (const [a, b, width, height] of spans) {
        if (a > right) break;
        if (b <= row && row < b + height) right = Math.max(right, a + width);
      }
      if (right < x + w) return false;
    }
    return true;
  }

  function showUncovered() {
    exceptions = [];
    caution.replaceChildren();
    caution.hidden = true;
    const pending = identifiers.filter(line => !covered(line.bounds));
    if (!pending.length) return;
    const title = document.createElement('h3');
    title.textContent = 'Check visible details';
    const note = document.createElement('p');
    note.textContent = 'These lines may identify someone. Cover each line or choose to leave it visible. Check the rest of the image too.';
    caution.append(title, note);
    for (const line of pending) {
      const cover = document.createElement('button');
      cover.type = 'button';
      cover.textContent = 'Cover ' + line.description;
      cover.onclick = () => addMask(line.box);
      const label = document.createElement('label');
      label.className = 'approve';
      const keep = document.createElement('input');
      keep.type = 'checkbox';
      keep.autocomplete = 'off';
      keep.onchange = invalidateApproval;
      label.append(keep, 'I checked ' + line.description + ' and intend to leave it visible.');
      caution.append(cover, label);
      exceptions.push(keep);
    }
    caution.hidden = false;
  }

  function readyToConfirm() {
    return !reading && exceptions.every(check => check.checked);
  }

  function updateExportButton() {
    confirmation.disabled = !readyToConfirm();
    exportButton.disabled = exportPending || confirmation.disabled || !confirmation.checked;
  }

  function invalidateApproval() {
    maskRevision += 1;
    confirmation.checked = false;
    updateExportButton();
  }

  function updateMaskControls() {
    showUncovered();
    invalidateApproval();
    element('maskedImageExport').hidden = !exportAvailable || masks.length === 0;
    element('undoImageMask').disabled = masks.length === 0;
  }

  function addMask(box) {
    if (!original || !box) return;
    if (masks.length === maxMasks) {
      setStatus('The image holds 128 masks. Undo a mask before adding another one.');
      return;
    }
    masks.push(box);
    updateMaskControls();
    renderMasks();
    setStatus(`${masks.length} ${masks.length === 1 ? 'mask' : 'masks'} applied.`);
  }

  function imagePoint(event) {
    const bounds = canvas.getBoundingClientRect();
    return [
      canvas.width * (event.clientX - bounds.left - canvas.clientLeft) / canvas.clientWidth,
      canvas.height * (event.clientY - bounds.top - canvas.clientTop) / canvas.clientHeight
    ];
  }

  canvas.addEventListener('pointerdown', event => {
    if (!original || drag || !event.isPrimary || event.button !== 0) return;
    drag = {pointer: event.pointerId, start: imagePoint(event), box: null};
    canvas.setPointerCapture(event.pointerId);
  });

  canvas.addEventListener('pointermove', event => {
    if (drag?.pointer !== event.pointerId) return;
    drag.box = clampBox(...drag.start, ...imagePoint(event));
    renderMasks();
  });

  canvas.addEventListener('pointerup', event => {
    if (drag?.pointer !== event.pointerId) return;
    const [x, y] = imagePoint(event);
    const [startX, startY] = drag.start;
    drag = null;
    const box = clampBox(startX, startY, x, y);
    if (Math.abs(startX - x) >= 2 && Math.abs(startY - y) >= 2) addMask(box);
    else renderMasks();
  });

  for (const eventName of ['pointercancel', 'lostpointercapture']) {
    canvas.addEventListener(eventName, event => {
      if (drag?.pointer !== event.pointerId) return;
      drag = null;
      if (original) renderMasks();
    });
  }

  function addCoordinateMask() {
    const inputs = ['maskLeft', 'maskTop', 'maskWidth', 'maskHeight'].map(element);
    const [left, top, width, height] = inputs.map(input => input.valueAsNumber);
    if (inputs.some(input => !input.validity.valid || !Number.isFinite(input.valueAsNumber)) ||
        left + width > 100 || top + height > 100) {
      setStatus('Enter a mask inside the image. Left plus width and top plus height must each be at most 100.');
      return;
    }
    addMask(clampBox(canvas.width * left / 100, canvas.height * top / 100,
      canvas.width * (left + width) / 100, canvas.height * (top + height) / 100));
  }

  function loadEngine() {
    if (!engineReady) {
      engineReady = new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = codec + '/tesseract.min.js';
        script.onload = () => resolve(window.Tesseract);
        script.onerror = () => {
          script.remove();
          reject(new Error('Local text detection could not start.'));
        };
        document.head.append(script);
      }).catch(error => {
        engineReady = null;
        throw error;
      });
    }
    return engineReady;
  }

  function renderTextLines(blocks) {
    const suggestions = element('imageTextSuggestions');
    suggestions.replaceChildren();
    identifiers = [];
    const lines = (blocks ?? []).flatMap(block => block.paragraphs ?? [])
      .flatMap(paragraph => paragraph.lines ?? []);
    let added = 0;
    for (const line of lines.slice(0, 160)) {
      const text = line.text?.trim();
      const {x0, y0, x1, y1} = line.bbox ?? {};
      if (!text || ![x0, y0, x1, y1].every(Number.isFinite) || x1 <= x0 || y1 <= y0) continue;
      const padding = Math.max(4, Math.ceil((y1 - y0) * 0.15));
      const box = clampBox(x0 - padding, y0 - padding, x1 + padding, y1 + padding);
      if (!box) continue;
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'secondary';
      const label = identifierLabel(text);
      const bounds = clampBox(x0, y0, x1, y1);
      if (label && bounds) {
        // Avoid copying the recognized name or number into warning text or attributes.
        const description = label + ' · line ' + (added + 1) + ' (' + Math.round(y0 * 100 / canvas.height) + '% down)';
        identifiers.push({description, bounds, box});
        button.textContent = 'Mask ' + description;
      } else {
        button.textContent = 'Mask line · ' + text;
      }
      button.onclick = () => addMask(box);
      item.append(button);
      suggestions.append(item);
      added += 1;
    }
    suggestions.hidden = added === 0;
    showUncovered();
    return added;
  }

  async function findText() {
    if (!original || reading) return;
    reading = true;
    showUncovered();
    invalidateApproval();
    const current = generation;
    let worker = null;
    let timeout;
    element('findImageText').disabled = true;
    setStatus('Reading text on this device…');
    try {
      const engine = await loadEngine();
      if (current !== generation) return;
      const deadline = new Promise((_, reject) => {
        timeout = setTimeout(() => reject(new Error('Local text detection timed out.')), 35_000);
      });
      const start = engine.createWorker('eng', 1, {
        workerPath: codec + '/local-worker.js',
        corePath: codec + '/tesseract-core-lstm.wasm.js',
        langPath: codec,
        workerBlobURL: false,
        gzip: false,
        cacheMethod: 'none'
      }).then(instance => {
        if (current !== generation || !timeout) {
          instance.terminate().catch(() => {});
          return null;
        }
        worker = instance;
        activeWorker = instance;
        return instance;
      });
      if (!await Promise.race([start, deadline])) return;
      const image = document.createElement('canvas');
      image.width = canvas.width;
      image.height = canvas.height;
      paintImage(image, []);
      const result = await Promise.race([
        worker.recognize(image, {}, {text: false, blocks: true}), deadline
      ]);
      image.width = 0;
      image.height = 0;
      if (current !== generation) return;
      const count = renderTextLines(result.data.blocks);
      setStatus(count
        ? 'Choose a detected line to mask it, and check the image for anything missed.'
        : 'No text was found. You can draw masks or enter their positions.');
    } catch {
      if (current === generation) {
        setStatus('Local text detection was unavailable. You can draw masks or enter their positions.');
      }
    } finally {
      clearTimeout(timeout);
      timeout = null;
      if (worker && activeWorker === worker) {
        activeWorker = null;
        worker.terminate().catch(() => {});
      }
      if (current === generation) {
        reading = false;
        element('findImageText').disabled = false;
        updateExportButton();
      }
    }
  }

  function exportIsApproved(current, approvedRevision) {
    return current === generation && approvedRevision === maskRevision && readyToConfirm() && confirmation.checked;
  }

  async function saveAndroidCopy(blob, current, approvedRevision) {
    try {
      const bytes = await blob.arrayBuffer();
      if (!exportIsApproved(current, approvedRevision)) return;
      const outcome = await new Promise((resolve, reject) => {
        androidPng.onmessage = event => resolve(event.data);
        try {
          androidPng.postMessage(bytes);
        } catch (error) {
          reject(error);
        }
      });
      if (!exportIsApproved(current, approvedRevision)) return;
      const message = {
        saved: 'Masked PNG saved.',
        cancelled: 'Save cancelled.',
        write_failed: 'The masked PNG could not be saved. Check the chosen folder for an incomplete copy.'
      }[outcome] ?? 'Android could not save the masked PNG.';
      setStatus(message);
    } catch {
      if (exportIsApproved(current, approvedRevision)) setStatus('Android could not save the masked PNG.');
    } finally {
      androidPng.onmessage = null;
    }
  }

  async function saveIOSCopy(blob, current, approvedRevision) {
    try {
      const encoded = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(reader.error);
        reader.readAsDataURL(blob);
      });
      if (!exportIsApproved(current, approvedRevision)) return;
      const prefix = 'data:image/png;base64,';
      if (typeof encoded !== 'string' || !encoded.startsWith(prefix)) {
        setStatus('The masked PNG could not be saved.');
        return;
      }
      const result = await iosPng.postMessage({pngBase64: encoded.slice(prefix.length)});
      if (!exportIsApproved(current, approvedRevision)) return;
      setStatus({
        saved: 'Masked PNG saved.',
        cancelled: 'Save cancelled.'
      }[result?.status] ?? 'The masked PNG could not be saved.');
    } catch {
      if (exportIsApproved(current, approvedRevision)) setStatus('The masked PNG could not be saved.');
    }
  }

  async function downloadMaskedCopy() {
    if (!exportAvailable || exportPending || !original || !masks.length || !readyToConfirm() || !confirmation.checked) return;
    const current = generation;
    const approvedRevision = maskRevision;
    const output = document.createElement('canvas');
    exportPending = true;
    updateExportButton();
    try {
      output.width = canvas.width;
      output.height = canvas.height;
      paintImage(output, masks);
      const blob = await new Promise(resolve => output.toBlob(resolve, 'image/png'));
      output.width = 0;
      output.height = 0;
      if (!exportIsApproved(current, approvedRevision)) return;
      if (!blob) {
        setStatus('The masked PNG could not be created.');
        return;
      }
      if (androidPng) {
        await saveAndroidCopy(blob, current, approvedRevision);
        return;
      }
      if (iosPng) {
        await saveIOSCopy(blob, current, approvedRevision);
        return;
      }
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'masked-bill.png';
      document.body.append(link);
      try {
        link.click();
        setStatus('Masked PNG prepared for download.');
      } finally {
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }
    } catch {
      if (exportIsApproved(current, approvedRevision)) setStatus('The masked PNG could not be saved.');
    } finally {
      output.width = 0;
      output.height = 0;
      exportPending = false;
      updateExportButton();
    }
  }

  element('openImageReview').onclick = openReview;
  element('closeImageReview').onclick = () => {
    clearReview();
    element('openImageReview').focus();
  };
  element('findImageText').onclick = findText;
  element('addCoordinateMask').onclick = addCoordinateMask;
  element('undoImageMask').onclick = () => {
    if (!original || !masks.pop()) return;
    updateMaskControls();
    renderMasks();
    setStatus('Last mask removed.');
  };
  confirmation.onchange = () => {
    maskRevision += 1;
    updateExportButton();
  };
  exportButton.onclick = downloadMaskedCopy;
  window.wrongCodeImageReview = {setDocument};
})();
