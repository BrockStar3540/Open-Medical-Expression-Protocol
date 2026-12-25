# Rdactor

Rdactor is a free image redaction tool that runs on your device. It finds lines of English text on PNG and JPEG bill images. You choose the areas to cover. The exported PNG contains painted pixels. The original remains unchanged.

Run from the repository root with Python 3.11 or later.

```sh
python3 rdactor/serve.py
```

Open [the local page](http://127.0.0.1:8765) in a modern browser. Use `--port 8766` if needed. Press Ctrl+C to stop. The local server serves a fixed list of assets. It has no upload route. The browser loads the included English recognition model locally. You can draw boxes even when OCR fails.

1. Choose a fictional PNG or JPEG up to 32 MiB, 8 megapixels and 4,096 pixels per side.
2. Select **Find text** and click a line, drag a rectangle or enter its coordinates.
3. Check each visible line flagged after **Find text**. Choose **Cover** to mask it, or explicitly confirm that this line should remain visible. Drawing over only part of the detected text still triggers review. Changing or undoing a mask, running recognition again or replacing the image clears these choices and the final confirmation.
4. Inspect the whole image for missed details, including handwriting and barcodes.
5. Confirm the copy and choose **Save masked PNG**. Inspect the saved file and choose your storage location carefully.

The reminders use common English labels such as CLAIM ID, PATIENT and DOB in up to the first 160 detected lines. OCR can miss details or flag harmless text. Manual masking without OCR has no automatic reminders. Treat reviewed copies as sensitive. Rdactor does not certify that all identifiers are gone. It does not assign replacement identities or call Pdactor. This build includes the browser component. The browser version exports a separate PNG.

## Embed and inspect

Use the documented page as a standalone local tool. To integrate the browser component, retain the controls in `index.html`, serve the local OCR folder at `/ocr-engine/7.0.0/`, then call `window.wrongCodeImageReview.setDocument({name, content_base64})` with a fresh object containing bare base64. Use `setDocument(null)` to clear the input. The standalone loader demonstrates selection and reset. Never preselect the confirmation box.

The application uses [AGPLv3](../LICENSE) with the [OMEP application permission](../LICENSES/application-exception.txt). The [vendor notice](ocr-engine/7.0.0/NOTICE.txt) and [upstream manifest](ocr-engine/7.0.0/VENDOR.json) accompany the OCR files. The local page offers a source archive. The browser port uses the Wrong Code image component and OCR assets from revision `896dcdb996c3c2457a62ab8d65234eeca6c41fe5`.

## Repeat the browser check

The optional test needs Pillow, Playwright, a Chromium browser and DejaVu Sans. It generates fictional PNG and JPEG inputs at runtime. From the repository root run `python3 tests/rdactor_browser.py`. If needed, point `CHROMIUM` at the browser executable and `RDACTOR_TEST_FONT` at the font file. The test checks OCR, approval reset, output pixels, the unchanged original and local-only requests.
