import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
const require = createRequire(import.meta.url);
const script = join(dirname(dirname(require.resolve('three'))), 'examples/jsm/libs/basis/basis_transcoder.js');
const factory = new Function('require', '__filename', '__dirname',
    readFileSync(script, 'utf8') + '\nreturn BASIS;')(require, script, dirname(script));
const basis = await factory({ wasmBinary: readFileSync(script.replace(/\.js$/, '.wasm')) });
basis.initializeBasis();

const decoded = new Map();
export function image(texture) {
    if (!texture) return null;
    if (decoded.has(texture)) return decoded.get(texture);
    if (texture.getMimeType() !== 'image/ktx2') throw new Error('Expected a pinned KTX2 texture.');
    const file = new basis.KTX2File(texture.getImage());
    try {
        const width = file.getWidth(), height = file.getHeight();
        const rgba32 = 13;
        if (!width || !height || !file.startTranscoding()) throw new Error('Invalid texture: ' + texture.getName());
        const pixels = new Uint8Array(file.getImageTranscodedSizeInBytes(0, 0, 0, rgba32));
        if (!file.transcodeImage(pixels, 0, 0, 0, rgba32, 0, -1, -1) || pixels.length !== width * height * 4)
            throw new Error('Texture transcoding failed: ' + texture.getName());
        const result = { width, height, pixels };
        decoded.set(texture, result);
        return result;
    } finally {
        file.close();
        file.delete();
    }
}
