#!/usr/bin/env python3
"""
Download the stock trading RL model from Hugging Face
"""

from huggingface_hub import hf_hub_download
import os

def download_model_files():
    """Download all necessary files from the Hugging Face model repository"""
    
    repo_id = "Adilbai/stock-trading-rl-agent"
    
    # Create models directory
    os.makedirs("models", exist_ok=True)
    
    # Files to download
    files_to_download = [
        "best_model.zip",
        "final_model.zip", 
        "scaler.pkl",
        "config.json",
        "evaluation_results.json",
        "training_summary.json"
    ]
    
    print(f"Downloading model files from {repo_id}...")
    
    for filename in files_to_download:
        try:
            print(f"Downloading {filename}...")
            file_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                local_dir="models",
                local_dir_use_symlinks=False
            )
            print(f"✅ Downloaded: {filename}")
        except Exception as e:
            print(f"❌ Failed to download {filename}: {e}")
    
    print("🎉 Model download complete!")

if __name__ == "__main__":
    download_model_files()
