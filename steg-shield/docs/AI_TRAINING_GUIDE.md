# 🤖 STEG-SHIELD AI Training Guide

## 📋 Overview

Hướng dẫn train AI model phân loại bạo lực học đường sử dụng PhoBERT.

## 🚀 Quick Start (3 steps)

### Step 1: Install Dependencies

```bash
cd steg-shield/backend
pip install -r requirements.txt
```

### Step 2: Prepare Dataset

#### Option A: Use synthetic data (demo)

```bash
# Generate synthetic dataset
python generate_training_data.py
```

This creates:
- `data/violence_basic.csv` (500 samples)
- `data/violence_large.csv` (2000 samples)

#### Option B: Use your own data

**CSV Format:**
```csv
text,label
"nội dung tin nhắn",0-4
```

Save as `data/violence_data.csv`

**Folder Format:**
```
data/
├── normal/
│   ├── 001.txt
│   └── ...
├── level_1/
├── level_2/
├── level_3/
└── level_4/
```

### Step 3: Train Model

```bash
# From CSV
python -m app.services.ai_trainer --data data/violence_basic.csv --type csv

# From folders
python -m app.services.ai_trainer --data data/violence_dataset --type folders
```

## 📊 Training Parameters

Default (good for most cases):
- Epochs: 3-5
- Batch size: 16
- Learning rate: 2e-5
- Max length: 256

For better results:
- More epochs (5-10)
- Larger batch size (32) if GPU available
- More data (2000+ samples)

## 📈 Expected Results

| Dataset Size | Expected Accuracy | Training Time |
|-------------|-------------------|---------------|
| 500 samples | 70-75% | ~10 min |
| 1000 samples | 80-85% | ~20 min |
| 2000+ samples | 85-90% | ~40 min |

## 🔧 Advanced Options

```python
from app.services.ai_trainer import ViolenceClassifierTrainer

trainer = ViolenceClassifierTrainer(
    model_name="vinai/phobert-base-v2",
    output_dir="./steg_shield_model"
)

results = trainer.train(
    data_source="data/violence_data.csv",
    data_type="csv",
    num_epochs=5,
    batch_size=16,
    learning_rate=2e-5,
    warmup_steps=100,
    weight_decay=0.01
)
```

## 📁 Output Files

After training, you'll get:

```
steg_shield_model/
├── final_model/           # Trained model
│   ├── config.json
│   ├── pytorch_model.bin
│   └── tokenizer files
├── training_results.json   # Metrics
├── logs/                  # Training logs
└── checkpoint-*           # Epoch checkpoints
```

## ✅ Verify Training

```python
# Load and test model
from transformers import AutoModelForSequenceClassification, AutoTokenizer

model = AutoModelForSequenceClassification.from_pretrained("./steg_shield_model/final_model")
tokenizer = AutoTokenizer.from_pretrained("./steg_shield_model/final_model")

# Test prediction
text = "đừng nói chuyện với nó nữa"
inputs = tokenizer(text, return_tensors="pt")
outputs = model(**inputs)
prediction = outputs.logits.argmax(-1).item()

print(f"Predicted level: {prediction}")  # Should be 2
```

## 🎯 Next Steps

1. **Review results**: Check `training_results.json`
2. **Improve data**: Add more real examples
3. **Re-train**: Train with better data
4. **Deploy**: Integrate into STEG-SHIELD API

---

**Need help?** Check `DATASET_REQUIREMENTS.md` for data preparation details.
