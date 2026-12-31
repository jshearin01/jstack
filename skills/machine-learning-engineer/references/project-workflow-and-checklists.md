# ML Project Workflow, Checklists & Starter Snippets

Detailed phase-by-phase checklists and baseline code templates extracted from `../SKILL.md`.

## End-to-End ML Engineering Checklist

### Problem Framing (Do First)
- Define the business objective and translate it to an ML task type (classification, regression, ranking, generation, anomaly detection, clustering).
- Identify success metrics: both ML metrics (AUC-PR, RMSE) and business metrics (revenue, churn, cost).
- Determine data availability, label quality, and latency/throughput SLAs.
- Assess class imbalance and subgroup fairness risks early.
- **Shift-Left Distillation Check:** If replacing a costly LLM task/workflow (`L2-L4`) with classical ML (`L1`), reuse the logged `ai_invocation_log` + human-curated golden eval dataset (`../../llm-agent-architect/references/shift-left-and-distillation.md`) as the training/eval benchmark and keep the higher tier only as a low-confidence fallback.

### Data Pipeline
- Run EDA on distributions, correlations, missingness mechanisms (MCAR/MAR/MNAR), and outliers.
- Define train/val/test splits first (temporal or group-aware when applicable to avoid leakage).
- Version datasets with DVC, lakeFS, or a feature store (Feast).
- Use Polars/DuckDB for fast ETL on large tabular files; encapsulate transforms in a scikit-learn `Pipeline`.
- Document feature definitions, types, and lineage.

### Model Training & Evaluation
- Start with a strong baseline (logistic regression, ridge, or TabPFN v2 for small tabular sets <10k rows).
- Use experiment tracking (MLflow 3.x, Weights & Biases) from day one, logging hyperparameters, metrics, dataset hash, git commit, model signature, and artifacts.
- Automate hyperparameter search (Optuna, Ray Tune); use stratified CV for i.i.d. datasets and time-based splits for temporal data.
- Evaluate on the held-out test set **once** (never tune on the test set).
- Perform high-confidence error analysis, calibration checks (Brier score & reliability curve), subgroup fairness checks, and p95/p99 inference latency benchmarks.

### MLOps, Deployment & Monitoring
- Register models in MLflow Model Registry with input/output signatures and metadata tags (`dataset_md5`, `git_commit`, key metrics, `approved_by`).
- Promote via **Model Aliases** (`@challenger` -> `@champion`, retaining `@previous-champion` for instant rollback; do not use deprecated Stages).
- Prefer safe serialization (`safetensors` for PyTorch/HF, `skops` or ONNX for scikit-learn) over raw `pickle`.
- Match serving stack to workload: FastAPI/BentoML/LitServe (classical & custom PyTorch), **vLLM** or **SGLang** (LLMs), **NVIDIA Triton** (multi-framework GPU), batch, streaming, or edge (ONNX/WebGPU).
- Containerize with slim base images, `uv`-pinned lockfiles, non-root user, `/health` + `/predict`, and shadow/canary rollouts (`HTTPRoute` / Istio `v1`).
- Monitor prediction distribution, input feature drift (Evidently 0.7+, Arize, Prometheus + Grafana), latency/errors, and business KPIs with explicit retraining triggers.

### Deep Learning & LLM Training Checks
- Start from modern pre-trained backbones instead of training from scratch when a strong foundation model exists.
- Use `torch.amp.autocast("cuda", dtype=...)`; prefer `bfloat16` on Ampere/Hopper/Blackwell GPUs and **never** pair `GradScaler` with `bfloat16`.
- Add gradient clipping (`clip_grad_norm_`, max=1.0), `torch.compile(model)` where supported, and SDPA or FlashAttention-3/4.
- For LLM adaptation: use LoRA/QLoRA (PEFT/TRL/Unsloth/torchtune) for SFT, and **DPO / GRPO / RLVR** for alignment & verifiable reasoning tasks.
- Scale multi-GPU training with DDP or **FSDP2** (`fully_shard`) and FP8/FP4 where hardware supports it.

---

## Standard Project Layout

```text
ml_project/
├── data/               # .dvc tracked, never commit raw data
│   ├── raw/
│   ├── processed/
│   └── features/
├── notebooks/          # Exploration only, never production code
├── src/
│   ├── data/           # Polars/DuckDB loaders, split logic
│   ├── features/       # Feature engineering pipelines
│   ├── models/         # Model definitions and training
│   ├── evaluation/     # Metrics, calibration, fairness, error analysis
│   └── serving/        # FastAPI / vLLM / BentoML serving
├── tests/              # Unit + integration + data-contract tests
├── configs/            # Hydra or YAML configs (no hardcoded params)
├── pyproject.toml      # Managed with uv (uv.lock committed)
├── dvc.yaml            # DVC pipeline stages
└── params.yaml         # Hyperparameters versioned with Git
```

---

## Core Code Templates

### Leak-Safe Feature Pipeline (`scikit-learn` + XGBoost)

```python
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

preprocessor = ColumnTransformer([
    ("num", StandardScaler(), numeric_features),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
])

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", XGBClassifier(**params)),
])

pipeline.fit(X_train, y_train)  # Fit ONLY on training data
```

### MLflow 3.x Experiment Tracking

```python
import mlflow
from mlflow.models import infer_signature

mlflow.set_tracking_uri("http://mlflow.internal:5000")
mlflow.set_experiment("fraud-detection-v3")

with mlflow.start_run(tags={"git_commit": get_git_hash(), "data_md5": get_dvc_md5("data/features/train.csv")}):
    mlflow.log_params(params)
    mlflow.log_metrics({"val_auc": auc, "val_f1": f1, "val_precision": precision})
    mlflow.sklearn.log_model(
        pipeline,
        name="model",  # MLflow 3.x (replaces deprecated artifact_path)
        signature=infer_signature(X_train, y_pred),
        input_example=X_train.iloc[:5],
        registered_model_name="FraudDetector",
    )
```

### FastAPI Serving with MLflow Model Aliases

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
import mlflow.pyfunc
import pandas as pd

model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    # Load by Model Alias (@champion), NOT deprecated stages (/Production)
    model = mlflow.pyfunc.load_model("models:/FraudDetector@champion")
    yield

app = FastAPI(lifespan=lifespan)

class Features(BaseModel):
    amount: float
    hour: int
    country: str

@app.post("/predict")
def predict(features: Features):
    df = pd.DataFrame([features.model_dump()])
    prediction = model.predict(df)
    return {"prediction": prediction.tolist()}

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}
```

### PyTorch 2.x Mixed-Precision Training Step

```python
import torch
from torch.amp import GradScaler, autocast

device = get_device()
amp_dtype = torch.bfloat16 if (device.type == "cuda" and torch.cuda.is_bf16_supported()) else torch.float16
# GradScaler is ONLY needed for float16; never enable it with bfloat16
scaler = GradScaler("cuda", enabled=(device.type == "cuda" and amp_dtype == torch.float16))

model.train()
optimizer.zero_grad(set_to_none=True)

with autocast(device_type=device.type, dtype=amp_dtype, enabled=(device.type == "cuda")):
    logits = model(X.to(device))
    loss = criterion(logits, y.to(device))

scaler.scale(loss).backward()
scaler.unscale_(optimizer)
torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
scaler.step(optimizer)
scaler.update()
```
