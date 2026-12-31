---
name: chrome-developer
description: >
  Expert Chrome platform developer skill covering advanced browser APIs and local AI. Use whenever
  working on Chrome extensions (Manifest V3, service workers, offscreen documents, declarativeNetRequest),
  WebAssembly (Wasm 3.0, SIMD, Threads, GC, Memory64, wasm-bindgen-cli, Emscripten), WebGPU (compute
  shaders, WGSL, render bundles), WebNN (MLTensor, MLGraphBuilder), Chrome Built-in AI (Gemini Nano
  LanguageModel Prompt API, Summarizer, Translator, LanguageDetector, Writer, Rewriter, Proofreader),
  local ML inference (Transformers.js v3/v4, ONNX Runtime Web, WebLLM, Qwen3, Gemma 3/3n, Phi-4-mini,
  SmolLM3), or IndexedDB (NoSQL, relational, native Float32Array vector search, graph traversal, PGlite
  + pgvector, and Cache API model caching). Also use for Chrome DevTools, internal diagnostic pages,
  and performance profiling.
---

# Chrome Developer Platform Skill

Build production Chrome extensions, WebGPU/WebNN/Wasm 3.0 compute apps, on-device AI experiences, and IndexedDB-backed browser databases using current Chrome APIs. Load [references/quick-start-snippets.md](references/quick-start-snippets.md) for starter code and domain references below for deep guides.

## Capability & Maturity Map

| Domain | Key APIs / Toolchains | Maturity | Deep Reference |
|---|---|---|---|
| **Chrome Extensions (MV3)** | Service Workers, Offscreen Docs, `declarativeNetRequest` (30k dynamic rules), Side Panel | Stable | [chrome-extensions-mv3.md](references/chrome-extensions-mv3.md) |
| **WebAssembly 3.0** | GC, Memory64, Relaxed SIMD, Threads, Tail Calls, Exceptions (`wasm-bindgen-cli`, `trunk`, Emscripten) | Stable | [webgpu-webnn-webassembly.md](references/webgpu-webnn-webassembly.md) |
| **WebGPU** | Compute & Render Pipelines, WGSL, `adapter.info`, Render Bundles, Compatibility Mode | Stable | [webgpu-webnn-webassembly.md](references/webgpu-webnn-webassembly.md) |
| **WebNN** | `MLContext`, `MLGraphBuilder`, `MLTensor` (`createTensor`/`writeTensor`/`dispatch`/`readTensor`) | Origin Trial | [webgpu-webnn-webassembly.md](references/webgpu-webnn-webassembly.md) |
| **Chrome Built-in AI** | `Summarizer`/`Translator`/`LanguageDetector` (Chrome 138+); `LanguageModel` (Chrome 148+); `Writer`/`Rewriter`/`Proofreader` (OT) | Stable / OT | [chrome-builtin-ai.md](references/chrome-builtin-ai.md) |
| **Local ML + HF WebGPU** | **Transformers.js v4** (C++ WebGPU runtime) & v3, ONNX Runtime Web, WebLLM | Stable | [hf-webgpu-models.md](references/hf-webgpu-models.md) |
| **IndexedDB & PGlite** | `idb`, native `Float32Array` vector store, Graph DB, Cache API, PGlite + `pgvector` | Stable | [indexeddb-advanced.md](references/indexeddb-advanced.md) |

## Key Invariants by Domain

### 1. Chrome Extensions (MV3)
Register all event listeners synchronously at top level in `background.js` (service workers suspend when idle). Persist state in `chrome.storage.local` (10MB default, unlimited with `unlimitedStorage`), `chrome.storage.session`, or **IndexedDB**. Use Offscreen documents for DOM APIs (never list `offscreen.html` in `web_accessible_resources`). Pick either `action.default_popup` or `chrome.action.onClicked`, return `true` from `onMessage` only for async replies, and use `requestDomains` / `initiatorDomains` in `declarativeNetRequest`. Starter in `scripts/extension-boilerplate/`.

### 2. WebAssembly 3.0, WebGPU & WebNN
- **Wasm:** `wasm-pack` is archived; build Rust with `cargo build --target wasm32-unknown-unknown --release` + `wasm-bindgen-cli` (or `trunk`) and `wasm-opt -O3 --enable-simd`. Emscripten uses `--use-port=emdawnwebgpu`. Threads require COOP (`same-origin`) + COEP (`require-corp`). Feature-detect via named imports from `wasm-feature-detect`.
- **WebGPU:** Use synchronous **`adapter.info`** (`requestAdapterInfo` removed in Chrome 127+). Build render bundles via `device.createRenderBundleEncoder(...).finish()`. Use `{ featureLevel: 'compatibility' }` for older GPUs; remember `adapter.limits.maxBufferSize` is per-buffer, not total VRAM.
- **WebNN:** Legacy `dimensions` and `context.compute()` are gone; use `shape` descriptors, `MLTensor` (`createTensor` -> `writeTensor` -> `dispatch` -> `readTensor`), `averagePool2d`, and `quantizeLinear`/`dequantizeLinear` for NPU.

### 3. Chrome Built-in AI (Gemini Nano)
Pass system rules via **`initialPrompts: [{ role: 'system', content }]`** (removed `systemPrompt`). Track quotas with **`session.inputQuota`**, **`session.inputUsage`**, and **`session.measureInputUsage(prompt)`**. Gate `'downloadable'` creation behind **`navigator.userActivation.isActive`** using normalized `e.loaded`. Require `expectedInputs` for multimodal inputs, use **`responseConstraint`** (JSON Schema) for structured outputs, and route cloud fallbacks through a backend proxy (never embed API keys in client JS).

### 4. Local ML Inference & HuggingFace on WebGPU

| Framework | Best For | Key Notes |
|---|---|---|
| **Transformers.js (v3/v4)** | ONNX NLP, embeddings, vision, Whisper, small LLMs | v4 uses C++ WebGPU runtime; use `onnx-community/*` + `dtype: 'q4f16'` |
| **WebLLM** | Larger browser LLMs (3B-8B) with MLC WebGPU kernels | Qwen3 IDs omit `-Instruct` (`Qwen3-4B-q4f16_1-MLC`, `Qwen3-8B-q4f16_1-MLC`) |
| **ONNX Runtime Web** | Custom production ONNX models (`['webgpu', 'wasm']`) | Match `wasmPaths` to installed version |

Run inference inside a **Web Worker**, rely on Cache API (`env.useBrowserCache = true`), slice 2D `[batch, dims]` tensors on batch embeddings, and upload custom ONNX repos via `hf upload` (replaces `huggingface-cli`). Recommended models: `onnx-community/Qwen3-{0.6B,1.7B,4B}-ONNX`, `Phi-4-mini-instruct-ONNX`, `SmolLM3-3B-ONNX`, `gemma-3-1b-it-ONNX`, `embeddinggemma-300m-ONNX`, `Qwen3-Embedding-0.6B-ONNX`.

### 5. IndexedDB, PGlite & Diagnostics
Use **`idb`** in pages, workers, and MV3 service workers; inside `upgrade`, always call `tx.objectStore(...)` (never `db.transaction(...)`). Store embeddings natively as `Float32Array` (avoid `Array.from()`). For SQL + HNSW vector search, use **PGlite + `pgvector`** (format vector params as `` `[${vec.join(',')}]` ``). Diagnostic pages: `chrome://gpu`, `chrome://on-device-internals`, `chrome://extensions`, `chrome://flags`, DevTools -> Application.

## Reference Files & Runnable Scripts

- **References:** [quick-start-snippets.md](references/quick-start-snippets.md), [chrome-extensions-mv3.md](references/chrome-extensions-mv3.md), [webgpu-webnn-webassembly.md](references/webgpu-webnn-webassembly.md), [chrome-builtin-ai.md](references/chrome-builtin-ai.md), [hf-webgpu-models.md](references/hf-webgpu-models.md), [indexeddb-advanced.md](references/indexeddb-advanced.md)
- **Scripts:** `scripts/extension-boilerplate/`, [webgpu-compute-demo.js](scripts/webgpu-compute-demo.js), [local-inference-demo.js](scripts/local-inference-demo.js), [hf-webgpu-inference.js](scripts/hf-webgpu-inference.js), [indexeddb-patterns.js](scripts/indexeddb-patterns.js)
