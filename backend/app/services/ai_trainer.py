"""
STEG-SHIELD - AI Training Pipeline
Training script cho PhoBERT model phân loại bạo lực học đường
"""
import os
import json
import torch
import pandas as pd
import numpy as np
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    classification_report
)
from datasets import Dataset
from typing import Dict, List, Tuple
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ViolenceClassifierTrainer:
    """
    Training pipeline cho phân loại bạo lực học đường
    Sử dụng PhoBERT base model
    """

    def __init__(
        self,
        model_name: str = "vinai/phobert-base-v2",
        num_labels: int = 5,  # 0: Normal, 1-4: Level 1-4
        max_length: int = 256,
        output_dir: str = "./models"
    ):
        self.model_name = model_name
        self.num_labels = num_labels
        self.max_length = max_length
        self.output_dir = output_dir

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Label mapping
        self.label_map = {
            0: "normal",
            1: "level_1",
            2: "level_2",
            3: "level_3",
            4: "level_4"
        }
        self.reverse_label_map = {v: k for k, v in self.label_map.items()}

        # Initialize tokenizer and model
        logger.info(f"Loading tokenizer: {model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        self.model = None  # Will be loaded during training

    def load_data_from_csv(self, csv_path: str) -> pd.DataFrame:
        """
        Load data từ CSV file

        Format CSV:
        text,label
        "nội dung",0-4
        """
        logger.info(f"Loading data from {csv_path}")
        df = pd.read_csv(csv_path)

        # Validate columns
        if 'text' not in df.columns or 'label' not in df.columns:
            raise ValueError("CSV phải có columns 'text' và 'label'")

        # Clean data
        df = self._clean_data(df)

        logger.info(f"Loaded {len(df)} samples")
        logger.info(f"Label distribution:\n{df['label'].value_counts()}")

        return df

    def load_data_from_folders(self, data_dir: str) -> pd.DataFrame:
        """
        Load data từ thư mục có structure:
        data/
        ├── level_1/
        │   ├── 001.txt
        │   └── ...
        ├── level_2/
        ...
        ├── normal/
        ...
        """
        logger.info(f"Loading data from {data_dir}")

        data = []
        for label_name in os.listdir(data_dir):
            label_dir = os.path.join(data_dir, label_name)
            if not os.path.isdir(label_dir):
                continue

            # Map folder name to label
            label = self.reverse_label_map.get(label_name)
            if label is None:
                logger.warning(f"Unknown label folder: {label_name}")
                continue

            # Read all files in folder
            for filename in os.listdir(label_dir):
                if filename.endswith('.txt'):
                    file_path = os.path.join(label_dir, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            text = f.read().strip()
                            if text:
                                data.append({
                                    'text': text,
                                    'label': label
                                })
                    except Exception as e:
                        logger.warning(f"Error reading {file_path}: {e}")

        df = pd.DataFrame(data)
        df = self._clean_data(df)

        logger.info(f"Loaded {len(df)} samples from folders")
        logger.info(f"Label distribution:\n{df['label'].value_counts()}")

        return df

    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate data"""
        # Remove duplicates
        df = df.drop_duplicates(subset=['text'])

        # Remove empty texts
        df = df[df['text'].str.strip() != '']

        # Ensure labels are integers
        df['label'] = df['label'].astype(int)

        # Filter valid labels
        df = df[df['label'].between(0, self.num_labels - 1)]

        return df.reset_index(drop=True)

    def prepare_datasets(
        self,
        df: pd.DataFrame,
        test_size: float = 0.2,
        val_size: float = 0.1
    ) -> Tuple[Dataset, Dataset, Dataset]:
        """
        Split data thành train, validation, test sets
        """
        # First split: train + (val + test)
        train_df, temp_df = train_test_split(
            df,
            test_size=(val_size + test_size),
            stratify=df['label'],
            random_state=42
        )

        # Second split: val and test
        val_df, test_df = train_test_split(
            temp_df,
            test_size=test_size / (val_size + test_size),
            stratify=temp_df['label'],
            random_state=42
        )

        logger.info(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")

        # Convert to HuggingFace Datasets
        train_dataset = Dataset.from_pandas(train_df)
        val_dataset = Dataset.from_pandas(val_df)
        test_dataset = Dataset.from_pandas(test_df)

        return train_dataset, val_dataset, test_dataset

    def tokenize_function(self, examples):
        """Tokenize text for PhoBERT"""
        return self.tokenizer(
            examples['text'],
            truncation=True,
            max_length=self.max_length,
            padding=False  # Will be handled by DataCollator
        )

    def prepare_datasets_for_training(
        self,
        train_dataset: Dataset,
        val_dataset: Dataset,
        test_dataset: Dataset
    ) -> Tuple[Dataset, Dataset, Dataset]:
        """Tokenize datasets for training"""
        train_dataset = train_dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=['text']
        )
        val_dataset = val_dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=['text']
        )
        test_dataset = test_dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=['text']
        )

        # Rename label column to labels (expected by Trainer)
        train_dataset = train_dataset.rename_column('label', 'labels')
        val_dataset = val_dataset.rename_column('label', 'labels')
        test_dataset = test_dataset.rename_column('label', 'labels')

        return train_dataset, val_dataset, test_dataset

    def compute_metrics(self, eval_pred):
        """Compute metrics for evaluation"""
        predictions, labels = eval_pred
        predictions = np.argmax(predictions, axis=1)

        accuracy = accuracy_score(labels, predictions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            labels, predictions, average='weighted'
        )

        # Per-class metrics
        precision_per_class, recall_per_class, f1_per_class, _ = precision_recall_fscore_support(
            labels, predictions, average=None
        )

        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'precision_per_class': precision_per_class.tolist(),
            'recall_per_class': recall_per_class.tolist(),
            'f1_per_class': f1_per_class.tolist()
        }

    def train(
        self,
        data_source: str,
        data_type: str = 'csv',  # 'csv' or 'folders'
        num_epochs: int = 3,
        batch_size: int = 16,
        learning_rate: float = 2e-5,
        warmup_steps: int = 100,
        weight_decay: float = 0.01
    ) -> Dict:
        """
        Full training pipeline
        """
        logger.info("Starting training pipeline...")

        # 1. Load data
        if data_type == 'csv':
            df = self.load_data_from_csv(data_source)
        else:
            df = self.load_data_from_folders(data_source)

        if len(df) < 100:
            logger.warning("Dataset quá nhỏ (< 100 samples). Model sẽ không tốt.")

        # 2. Prepare datasets
        train_dataset, val_dataset, test_dataset = self.prepare_datasets(df)

        # 3. Tokenize
        train_dataset, val_dataset, test_dataset = self.prepare_datasets_for_training(
            train_dataset, val_dataset, test_dataset
        )

        # 4. Initialize model
        logger.info("Initializing model...")
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=self.num_labels
        )

        # 5. Training arguments
        training_args = TrainingArguments(
            output_dir=self.output_dir,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            warmup_steps=warmup_steps,
            weight_decay=weight_decay,
            learning_rate=learning_rate,
            logging_dir=f"{self.output_dir}/logs",
            logging_steps=50,
            evaluation_strategy="epoch",
            save_strategy="epoch",
            load_best_model_at_end=True,
            metric_for_best_model="f1",
            greater_is_better=True,
            report_to=None  # Disable wandb/tensorboard for now
        )

        # 6. Data collator
        data_collator = DataCollatorWithPadding(
            tokenizer=self.tokenizer,
            padding=True
        )

        # 7. Initialize Trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            data_collator=data_collator,
            compute_metrics=self.compute_metrics
        )

        # 8. Train
        logger.info("Starting training...")
        trainer.train()

        # 9. Evaluate on test set
        logger.info("Evaluating on test set...")
        test_results = trainer.evaluate(test_dataset)

        # 10. Generate predictions and confusion matrix
        predictions = trainer.predict(test_dataset)
        y_pred = np.argmax(predictions.predictions, axis=1)
        y_true = predictions.label_ids

        cm = confusion_matrix(y_true, y_pred)
        cls_report = classification_report(
            y_true,
            y_pred,
            target_names=[self.label_map[i] for i in range(self.num_labels)]
        )

        # 11. Save results
        results = {
            'test_results': test_results,
            'confusion_matrix': cm.tolist(),
            'classification_report': cls_report,
            'label_map': self.label_map
        }

        with open(f"{self.output_dir}/training_results.json", 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        logger.info(f"Training completed! Results saved to {self.output_dir}")
        logger.info(f"\nClassification Report:\n{cls_report}")

        # 12. Save final model
        trainer.save_model(f"{self.output_dir}/final_model")
        self.tokenizer.save_pretrained(f"{self.output_dir}/final_model")

        logger.info(f"Model saved to {self.output_dir}/final_model")

        return results


# ===== USAGE EXAMPLE =====

if __name__ == "__main__":
    # Example usage
    trainer = ViolenceClassifierTrainer(
        model_name="vinai/phobert-base-v2",
        output_dir="./steg_shield_model"
    )

    # Option 1: Train from CSV
    # results = trainer.train(
    #     data_source="data/violence_data.csv",
    #     data_type="csv",
    #     num_epochs=5,
    #     batch_size=16
    # )

    # Option 2: Train from folders
    # results = trainer.train(
    #     data_source="data/violence_dataset",
    #     data_type="folders",
    #     num_epochs=5,
    #     batch_size=16
    # )

    print("Training script ready! Provide data source to start training.")
