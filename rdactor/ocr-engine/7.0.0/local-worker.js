'use strict';

// The OCR engine receives image pixels. Its only fetch is the packaged English model.
const workerAsset = name => new URL(name, self.location.href).href;
const model = workerAsset('eng.traineddata');
const scripts = new Set([workerAsset('worker.min.js'), workerAsset('tesseract-core-lstm.wasm.js')]);
const fetchAsset = self.fetch.bind(self);
const importAsset = self.importScripts.bind(self);

self.fetch = (resource, options) => {
  const url = new URL(resource, self.location.href).href;
  if (url !== model || (options?.method && options.method !== 'GET') || options?.body != null) {
    return Promise.reject(new Error('Only the packaged OCR model can be fetched.'));
  }
  return fetchAsset(url, {method: 'GET', credentials: 'omit', redirect: 'error'});
};

self.importScripts = (...resources) => {
  const urls = resources.map(resource => new URL(resource, self.location.href).href);
  if (urls.some(url => !scripts.has(url))) {
    throw new Error('Only packaged OCR scripts can be loaded.');
  }
  importAsset(...urls);
};

// Prevent fallback transport from bypassing the worker's static asset allowlist.
self.XMLHttpRequest = undefined;
self.WebSocket = undefined;
self.EventSource = undefined;

self.importScripts(workerAsset('worker.min.js'));
