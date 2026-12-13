/// <reference types="vite/client" />
import { createWorker, OEM } from 'tesseract.js';
import workerPath from 'tesseract.js/dist/worker.min.js?url';
import corePath from 'tesseract.js-core/tesseract-core-lstm.wasm.js?url';
import modelPath from '@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz?url';

export async function readBillImage(file: File): Promise<string> {
  const image = await createImageBitmap(file);
  try {
    if (image.width * image.height > 20_000_000) return '';
  } finally {
    image.close();
  }
  const languageDirectory = new URL('.', new URL(modelPath, window.location.href)).href;
  let worker: Awaited<ReturnType<typeof createWorker>> | undefined;
  let finished = false;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let reportError: (reason: unknown) => void = () => {};
  const failure = new Promise<never>((_, reject) => {
    reportError = reject;
    timer = setTimeout(() => reject(new Error('OCR timed out')), 45000);
  });
  const recognize = async () => {
    const instance = await createWorker('eng', OEM.LSTM_ONLY, {
      workerPath, corePath, langPath: languageDirectory, cacheMethod: 'none', errorHandler: reportError,
    });
    if (finished) {
      await instance.terminate();
      return '';
    }
    worker = instance;
    const result = await instance.recognize(file);
    return result.data.text.slice(0, 32000);
  };
  try {
    return await Promise.race([recognize(), failure]);
  } finally {
    finished = true;
    clearTimeout(timer);
    await worker?.terminate();
  }
}
