---
name: machine-learning-engineer
description: "Expert ML engineering skill covering the full lifecycle — data ingestion, feature engineering, model training, evaluation, MLOps, and production deployment. Covers classical ML (scikit-learn, XGBoost, LightGBM, CatBoost, TabPFN v2) AND deep learning (PyTorch 2.x, CNNs, ModernBERT, LLMs, LoRA/QLoRA, DPO/GRPO/RLVR). Trigger on building ML pipelines, training/evaluating models, experiment tracking, model versioning/deployment, drift detection, hyperparameter tuning, PyTorch training loops, fine-tuning encoders or LLMs, building CNNs, LoRA/Unsloth/torchtune fine-tuning, MLflow 3.x setup, DVC, BentoML, vLLM/SGLang, FastAPI serving, or any MLOps question. Use for architecture decisions around PyTorch, scikit-learn, XGBoost, LightGBM, CatBoost, Polars, DuckDB, Hugging Face Transformers, PEFT, TRL, Kubeflow, or any ML framework."
---

# Machine Learning Engineer Skill

End-to-end production ML and deep learning engineering router covering framing, leak-free data pipelines, classical/deep training, MLOps, serving, and drift monitoring. Load the matching reference file on demand instead of pulling everything into context.

## Execution Phases (Follow in Order)

1. **Frame the Problem:** Define task type, ML + business metrics, latency/throughput SLAs, fairness risks, and check for **Shift-Left Distillation** when replacing costly `L2-L4` LLM paths with `L1` ML (`../llm-agent-architect/references/shift-left-and-distillation.md`).
2. **Data & Feature Engineering:** Split first (temporal/group-aware), run EDA, version data (DVC/lakeFS/Feast), and fit preprocessing exclusively inside a `Pipeline` on training data.
3. **Model Development & Tracking:** Benchmark a strong baseline (logistic/ridge/TabPFN v2), track every run in MLflow 3.x / W&B with git SHA + data hash + signature, and tune systematically (Optuna/Ray Tune).
4. **Evaluation:** Score on the held-out test set **once**; inspect asymmetric FP/FN thresholds, calibration (Brier score), subgroup fairness, and p95/p99 latency.
5. **Deployment & Serving:** Promote via MLflow **Model Aliases** (`@challenger` -> `@champion`), serialize safely (`safetensors`/`skops`/ONNX), containerize with `uv.lock`, and roll out via shadow or canary (`HTTPRoute` / Istio `v1`).
6. **Monitoring & Retraining:** Track feature/prediction drift (Evidently 0.7+, Prometheus + Grafana) with automated retraining triggers.

Read [references/project-workflow-and-checklists.md](references/project-workflow-and-checklists.md) for the complete phase-by-phase checklist, project tree, and starter Python snippets.

## Core Technology Stack

| Category | Recommended Tools |
|---|---|
| Languages & Packaging | Python 3.11-3.13, SQL, **`uv`** (`uv.lock` committed) |
| Data Processing | **Polars**, **DuckDB**, pandas, PyArrow |
| Classical / Tabular ML | scikit-learn, XGBoost, LightGBM, **CatBoost**, **TabPFN v2** (small tabular) |
| Deep Learning | PyTorch 2.x (`torch.amp`, `torch.compile`, SDPA, FSDP2), torchvision, timm |
| Transformers & Post-Training | Hugging Face Transformers, PEFT, TRL (`SFTTrainer`, `DPOTrainer`, `GRPOTrainer`), **Unsloth**, **torchtune**, FlashAttention-3/4 |
| Experiment Tracking & Registry | **MLflow 3.x** (Model Aliases), Weights & Biases |
| Data Versioning & Features | DVC, lakeFS, Feast |
| Pipeline Orchestration | Prefect, Airflow, Kubeflow Pipelines, Dagster |
| Model Serving | **vLLM**, **SGLang** (LLMs); FastAPI, BentoML, **LitServe**, **NVIDIA Triton**, Ray Serve, KServe *(TorchServe archived Aug 2025)* |
| Safe Serialization | **`safetensors`**, **`skops`**, ONNX Runtime |
| Monitoring & CI/CD | Evidently AI (0.7+), Prometheus, Grafana, OpenTelemetry, Docker, Kubernetes Gateway API |

## Model Family Decision Guide

- **Tabular (<10k rows):** Benchmark **TabPFN v2** alongside LightGBM, CatBoost, and XGBoost.
- **Tabular (10k-1M+ rows):** LightGBM, CatBoost, or XGBoost first; move to FT-Transformer/MLP only if trees plateau.
- **Text classification / retrieval:** **ModernBERT** or **DeBERTa-v3**; embeddings via **Qwen3-Embedding** or **EmbeddingGemma**.
- **Vision:** ConvNeXt, EfficientNetV2, or ViT for classification; **RF-DETR** or **YOLO12+** for detection.
- **Multimodal:** **Qwen3-VL** or **Gemma 3/4**.
- **LLM fine-tuning & post-training:** **Qwen3**, **Llama 4**, **Gemma 3/4**, **Phi-4**, **DeepSeek-V3.1** with LoRA/QLoRA (`TRL`/`Unsloth`/`torchtune`) plus **DPO / GRPO / RLVR** for preference or verifiable reasoning tasks.

## Common Pitfalls to Avoid

| Pitfall | Prevention |
|---|---|
| **Data leakage** | Fit all transformers only on training data; use scikit-learn `Pipeline` & native `TargetEncoder` |
| **Training-serving skew** | Reuse the exact fitted `Pipeline` or feature store definitions in serving |
| **Test set contamination** | Evaluate on the held-out test split exactly once at the end |
| **Deprecated MLflow stages** | Use Model Aliases (`@champion`, `@challenger`) and `name="model"` on MLflow 3.x |
| **AMP / `GradScaler` mismatch** | Use `torch.amp.autocast("cuda", dtype=...)` and enable `GradScaler` only for `float16` (never `bfloat16`) |
| **Unsafe deserialization** | Pass `weights_only=True` to `torch.load()`, prefer `safetensors`, `skops`, or ONNX over raw `pickle` |
| **4-bit LoRA merge corruption** | Save adapter, reload base model in `bf16`/`fp16` (unquantized), then `PeftModel.from_pretrained` + `merge_and_unload()` |
| **Unversioned data or envs** | Track datasets with DVC and lock Python environments with `uv.lock` |
| **No monitoring in prod** | Deploy Evidently 0.7+ / Prometheus drift checks alongside every model |

## Reference Files (Load on Demand)

- [references/project-workflow-and-checklists.md](references/project-workflow-and-checklists.md): Full phase checklists, project tree, and starter scikit-learn/MLflow/FastAPI/PyTorch templates
- [references/feature-engineering-guide.md](references/feature-engineering-guide.md): Polars/DuckDB ETL, native `TargetEncoder`, hashing, scaling, imputation, time-series features, feature stores
- [references/mlops-tools-and-workflow.md](references/mlops-tools-and-workflow.md): MLflow 3.x Model Aliases, DVC pipelines, `uv` CI/CD, orchestration, Evidently 0.7+ drift detection
- [references/model-evaluation-and-deployment.md](references/model-evaluation-and-deployment.md): Metrics, calibration, SHAP 0.45+, fairness, FastAPI `lifespan`, vLLM/SGLang/Triton/LitServe, Gateway API canary, alias rollback
- [references/deep-learning-and-transformers.md](references/deep-learning-and-transformers.md): PyTorch 2.x AMP/SDPA/FlashAttention-3/4/FSDP2, ModernBERT/Qwen3/Llama 4/Gemma 3/4/Phi-4/RF-DETR/YOLO12+, TRL/Unsloth/torchtune, DPO/GRPO/RLVR, FP8/FP4

## Bundled Scripts

- [scripts/feature_pipeline.py](scripts/feature_pipeline.py): End-to-end feature engineering pipeline with scikit-learn
- [scripts/experiment_tracking.py](scripts/experiment_tracking.py): MLflow 3.x experiment tracking & Optuna hyperparameter search template
- [scripts/model_evaluation.py](scripts/model_evaluation.py): Evaluation suite with metrics, calibration, fairness, and SHAP 0.45+
- [scripts/neural_network_training.py](scripts/neural_network_training.py): PyTorch training loop (`torch.amp`), ModernBERT fine-tuning, and TRL QLoRA with safe bf16 merge
