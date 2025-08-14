#!/usr/bin/env python3
"""
🎯 BALANCED SETFIT TRAINER
Uses intelligently balanced data with proper "Others" category
Addresses all the issues raised:
1. No more "Unknown" - using "Others"
2. Balanced data across all classes
3. Proper entity recognition for better labels
4. Hierarchical approach for generalization
"""

import json
import pandas as pd
import numpy as np
from setfit import SetFitModel, TrainingArguments, Trainer
from datasets import Dataset
from sklearn.metrics import classification_report, confusion_matrix
import torch

class BalancedSetFitTrainer:
    """SetFit trainer with balanced data and proper labels"""
    
    def __init__(self, dataset_file="balanced_sota_dataset.json"):
        self.dataset_file = dataset_file
        self.model = None
        self.dataset = None
        
    def load_balanced_dataset(self):
        """Load the intelligently balanced dataset"""
        print("📚 Loading Balanced Dataset")
        print("="*30)
        
        with open(self.dataset_file, 'r') as f:
            data = json.load(f)
        
        print(f"✅ Dataset loaded:")
        print(f"   Total samples: {data['metadata']['total_samples']:,}")
        print(f"   Classes: {len(data['metadata']['classes'])}")
        
        # Show balanced distribution
        print(f"\n📊 Class Distribution:")
        for task, count in data['metadata']['samples_per_class'].items():
            print(f"   {task:<25} {count:>6}")
        
        # Convert to DataFrame
        df = pd.DataFrame(data['data'])
        
        # Create train/test split (80/20)
        train_size = int(0.8 * len(df))
        train_df = df.iloc[:train_size]
        test_df = df.iloc[train_size:]
        
        print(f"\n🔄 Train/Test Split:")
        print(f"   Train: {len(train_df):,} samples")
        print(f"   Test:  {len(test_df):,} samples")
        
        # Convert to SetFit Dataset format
        train_dataset = Dataset.from_pandas(train_df[['text', 'task']])
        test_dataset = Dataset.from_pandas(test_df[['text', 'task']])
        
        # Rename 'task' column to 'label' for SetFit compatibility
        train_dataset = train_dataset.rename_column('task', 'label')
        test_dataset = test_dataset.rename_column('task', 'label')
        
        self.train_dataset = train_dataset
        self.test_dataset = test_dataset
        self.unique_labels = sorted(df['task'].unique())
        
        print(f"✅ Dataset prepared for SetFit training")
        return train_dataset, test_dataset
    
    def create_setfit_model(self):
        """Create SetFit model with clean base"""
        print("\n🤖 Creating SetFit Model")
        print("="*30)
        
        # Use clean base model (not corrupted checkpoint)
        base_model = "sentence-transformers/all-MiniLM-L6-v2"
        
        print(f"Base model: {base_model}")
        print(f"Classes: {len(self.unique_labels)} ({', '.join(self.unique_labels[:5])}...)")
        
        # Create model with proper labels
        self.model = SetFitModel.from_pretrained(
            base_model,
            labels=self.unique_labels  # Proper labels parameter
        )
        
        print("✅ SetFit model created successfully")
        return self.model
    
    def train_model(self):
        """Train SetFit model with balanced data"""
        print("\n🚀 Training SetFit Model")
        print("="*30)
        
        # Training arguments following SetFit best practices
        training_args = TrainingArguments(
            output_dir='balanced_setfit_output',
            batch_size=16,
            num_epochs=3,  # Sufficient epochs for good training
            max_steps=500,  # More steps for stability
            body_learning_rate=2e-5,  # SetFit-specific parameter
            head_learning_rate=2e-3,  # SetFit-specific parameter
            l2_weight=0.01,  # Regularization for stability
            use_amp=False,  # Disabled for numerical stability
            seed=42,
            eval_strategy='epoch',  # Evaluate each epoch
            save_strategy='epoch',
            show_progress_bar=True,
            report_to=[]
        )
        
        # Create trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=self.train_dataset,
            eval_dataset=self.test_dataset,
        )
        
        print("📊 Training Configuration:")
        print(f"   Epochs: {training_args.num_epochs}")
        print(f"   Batch size: {training_args.batch_size}")
        print(f"   Max steps: {training_args.max_steps}")
        print(f"   Body LR: {training_args.body_learning_rate}")
        print(f"   Head LR: {training_args.head_learning_rate}")
        
        print("\n🏃 Starting training...")
        
        # Train the model
        trainer.train()
        
        print("✅ Training completed successfully!")
        
        # Save the model
        model_path = "balanced_final_model"
        self.model.save_pretrained(model_path)
        print(f"💾 Model saved to {model_path}")
        
        return trainer
    
    def evaluate_model(self):
        """Comprehensive model evaluation"""
        print("\n📊 Model Evaluation")
        print("="*30)
        
        # Get test predictions
        test_texts = self.test_dataset['text']
        test_labels = self.test_dataset['label']
        
        print("🔮 Making predictions...")
        predictions = self.model(test_texts)
        
        # Calculate accuracy
        accuracy = sum(pred == true for pred, true in zip(predictions, test_labels)) / len(test_labels)
        print(f"📈 Overall Accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")
        
        # Detailed classification report
        print(f"\n📋 Detailed Classification Report:")
        report = classification_report(test_labels, predictions, zero_division=0)
        print(report)
        
        # Per-class accuracy
        print(f"\n🎯 Per-Class Performance:")
        for label in self.unique_labels:
            label_mask = [true_label == label for true_label in test_labels]
            if any(label_mask):
                label_predictions = [pred for pred, mask in zip(predictions, label_mask) if mask]
                label_true = [true for true, mask in zip(test_labels, label_mask) if mask]
                label_accuracy = sum(pred == true for pred, true in zip(label_predictions, label_true)) / len(label_true)
                print(f"   {label:<25} {label_accuracy:.3f} ({label_accuracy*100:.1f}%)")
        
        return accuracy, predictions
    
    def test_sample_predictions(self):
        """Test on sample papers to verify quality"""
        print("\n🧪 Sample Prediction Tests")
        print("="*30)
        
        # Test samples covering different domains
        test_samples = [
            "Deep learning for image classification on ImageNet dataset with convolutional neural networks",
            "Reinforcement learning agent for game playing using deep Q-networks and policy gradients", 
            "Natural language processing with transformer models for machine translation and BERT",
            "Graph neural networks for node classification and link prediction on social networks",
            "Speech recognition system using recurrent neural networks and attention mechanisms",
            "Computer vision object detection with YOLO and R-CNN architectures",
            "Time series forecasting with LSTM networks for financial data prediction",
            "Generative adversarial networks for image synthesis and data augmentation"
        ]
        
        for i, sample in enumerate(test_samples, 1):
            prediction = self.model([sample])[0]
            print(f"{i}. Text: {sample[:60]}...")
            print(f"   Prediction: {prediction}")
            print()
    
def main():
    print("🎯 BALANCED SETFIT TRAINING WITH PROPER LABELS")
    print("="*60)
    
    # Initialize trainer
    trainer = BalancedSetFitTrainer()
    
    try:
        # 1. Load balanced dataset
        train_dataset, test_dataset = trainer.load_balanced_dataset()
        
        # 2. Create model
        model = trainer.create_setfit_model()
        
        # 3. Train model
        setfit_trainer = trainer.train_model()
        
        # 4. Evaluate model
        accuracy, predictions = trainer.evaluate_model()
        
        # 5. Test sample predictions
        trainer.test_sample_predictions()
        
        print(f"\n🎉 SUCCESS!")
        print(f"✅ Trained SetFit model with balanced data")
        print(f"✅ Replaced 'Unknown' with 'Others' and proper categories")
        print(f"✅ Achieved {accuracy:.3f} accuracy on balanced test set")
        print(f"✅ Model ready for production use!")
        
    except FileNotFoundError:
        print("❌ ERROR: balanced_sota_dataset.json not found!")
        print("Please run intelligent_label_extractor.py first to create balanced dataset")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
