# Chrome Platform Quick-Start Snippets

Baseline starter snippets extracted from `../SKILL.md`. Consult the domain reference files for complete production templates.

## 1. MV3 Service Worker Top-Level Async Message Handler

```js
// background.js: register listeners synchronously at top level
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action === 'getSettings') {
    chrome.storage.local.get('settings').then(({ settings = {} }) => sendResponse(settings));
    return true; // Keep channel open ONLY for async responses
  }
});
```

## 2. Rust WebAssembly 3.0 Build (`wasm-bindgen-cli`)

```bash
cargo build --target wasm32-unknown-unknown --release
wasm-bindgen target/wasm32-unknown-unknown/release/my_crate.wasm --out-dir pkg --target web
```

## 3. WebGPU Adapter Info & Render Bundle

```js
const adapter = await navigator.gpu?.requestAdapter({ powerPreference: 'high-performance' });
if (!adapter) throw new Error('WebGPU unavailable');
const { vendor, architecture } = adapter.info; // synchronous
const device = await adapter.requestDevice();

const bundleEncoder = device.createRenderBundleEncoder({ colorFormats: [format] });
bundleEncoder.setPipeline(renderPipeline);
bundleEncoder.draw(3);
const bundle = bundleEncoder.finish();
renderPass.executeBundles([bundle]);
```

## 4. WebNN `MLTensor` Dispatch

```js
const context = await navigator.ml.createContext({ deviceType: 'gpu' }); // 'cpu' | 'gpu' | 'npu'
const builder = new MLGraphBuilder(context);
const x = builder.input('x', { dataType: 'float32', shape: [1, 128] });
const graph = await builder.build({ y: builder.relu(x) });

const inTensor = await context.createTensor({ dataType: 'float32', shape: [1, 128], writable: true });
const outTensor = await context.createTensor({ dataType: 'float32', shape: [1, 128], readable: true });
context.writeTensor(inTensor, inputData);
context.dispatch(graph, { x: inTensor }, { y: outTensor });
const result = new Float32Array(await context.readTensor(outTensor));
inTensor.destroy(); outTensor.destroy(); graph.destroy();
```

## 5. Chrome Built-in AI (`LanguageModel` Prompt API)

```js
const status = await LanguageModel.availability();
if (status === 'available' || (status === 'downloadable' && navigator.userActivation.isActive)) {
  const session = await LanguageModel.create({
    initialPrompts: [{ role: 'system', content: 'Respond concisely.' }],
    monitor(m) {
      m.addEventListener('downloadprogress', (e) => console.log(`${Math.round(e.loaded * 100)}%`));
    },
  });
  try {
    const cost = await session.measureInputUsage(userInput);
    if (cost < session.inputQuota - session.inputUsage) {
      const json = await session.prompt(userInput, { responseConstraint: myJsonSchema });
      console.log(JSON.parse(json));
    }
  } finally {
    session.destroy();
  }
}
```
