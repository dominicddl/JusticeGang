from huggingface_hub import login   
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer
from datasets import load_dataset
import torch
import os
import platform
import gc
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
login(token=hf_token)

###################################################################
# MPS Memory Management Setup
###################################################################
def setup_mps_memory_management():
    """Setup MPS memory management to prevent out of memory errors"""
    if platform.system() == "Darwin" and torch.backends.mps.is_available():
        # Set MPS memory fraction to use only 70% of available memory
        # Note: The ratio should be between 0.0 and 1.0
        os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"] = "0.7"
        
        # Alternative: Disable the watermark entirely for more aggressive memory management
        # os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"] = "0.0"
        
        # Enable memory efficient attention if available
        try:
            torch.backends.mps.empty_cache()
        except:
            pass
        
        print("🧠 MPS memory management configured (70% watermark)")

def clear_memory():
    """Clear GPU/MPS memory and run garbage collection"""
    if torch.backends.mps.is_available():
        try:
            torch.mps.empty_cache()
        except:
            pass
    gc.collect()

# Setup memory management
setup_mps_memory_management()

###################################################################
# Mac Detection and Device Setup
###################################################################
def setup_device_and_precision():
    """Setup device and precision based on platform"""
    if platform.system() == "Darwin":  # macOS
        if torch.backends.mps.is_available():
            device = "mps"
            print("🍎 Using Apple Silicon MPS backend")
        else:
            device = "cpu"
            print("💻 Using CPU backend")
        
        # Use float32 for Apple Silicon for better compatibility
        compute_dtype = torch.float32
        use_fp16 = False
        
    else:  # Linux/Windows
        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_dtype = torch.float16
        use_fp16 = torch.cuda.is_available()
        print(f"🖥️ Using {device} backend")
    
    return device, compute_dtype, use_fp16

device, compute_dtype, use_fp16 = setup_device_and_precision()

###################################################################
# 1. Model and Dataset Configuration
###################################################################
model_name = "mistralai/Mistral-7B-Instruct-v0.2"
dataset_path = "../data/complete_training_train_dataset.csv"
val_dataset_path = "../data/complete_training_val_dataset.csv"

###################################################################
# 2. Load the Model (Mac-compatible)
###################################################################
print("Loading model...")

# Mac-compatible model loading
if platform.system() == "Darwin":
    # For Mac, load in full precision initially
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=compute_dtype,
        device_map={"": device} if device != "cpu" else None,
        trust_remote_code=True,
        low_cpu_mem_usage=True,
    )
else:
    # For other platforms, you can still use quantization if available
    try:
        from transformers import BitsAndBytesConfig
        
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=compute_dtype,
            bnb_4bit_use_double_quant=True,
        )
        
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=bnb_config,
            device_map="auto",
            trust_remote_code=True,
        )
    except ImportError:
        # Fallback if bitsandbytes not available
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=compute_dtype,
            device_map="auto",
            trust_remote_code=True,
        )

###################################################################
# 3. Load and Configure the Tokenizer
###################################################################
print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_name)
tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"

###################################################################
# 4. Prepare the Model for LoRA Training (Mac-compatible)
###################################################################
print("Preparing model for LoRA training...")

# For Mac, we don't use prepare_model_for_kbit_training
if platform.system() != "Darwin":
    try:
        from peft import prepare_model_for_kbit_training
        model = prepare_model_for_kbit_training(model)
    except ImportError:
        print("Warning: prepare_model_for_kbit_training not available, continuing without it")

###################################################################
# 5. Configure the LoRA Adapters (Memory Optimized)
###################################################################
# Clear memory before creating PEFT model
clear_memory()

# Use smaller LoRA rank for memory efficiency on Mac
if platform.system() == "Darwin":
    lora_r = 8  # Smaller rank for less memory usage
    lora_alpha = 16
else:
    lora_r = 16
    lora_alpha = 32

peft_config = LoraConfig(
    r=lora_r,
    lora_alpha=lora_alpha,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
)

print(f"Creating PEFT model with rank {lora_r}...")
model = get_peft_model(model, peft_config)
model.print_trainable_parameters()

# Clear memory after model setup
clear_memory()

###################################################################
# 6. Load and Format the Dataset
###################################################################
print("Loading dataset...")
dataset = load_dataset("csv", data_files={
    "train": dataset_path,
    "validation": val_dataset_path
})

def formatting_func(sample):
    # Use only the 3 input fields: feature_id, feature_name, feature_description
    input_text = f"Feature ID: {sample['feature_id']}\nFeature Name: {sample['feature_name']}\nFeature Description: {sample['feature_description']}"
    
    # The target output that the model should learn to generate
    output_text = f"Flag: {sample.get('flag', 'N/A')}\nConfidence: {sample.get('confidence', 'N/A')}\nReasoning: {sample.get('reasoning', 'N/A')}\nRelated Regulations: {sample.get('related_regulations', 'N/A')}\nEvidence: {sample.get('evidence', 'N/A')}"
    
    # Format for instruction tuning: Input -> Expected Output
    return f"### Instruction:\nAnalyze this feature for regulatory compliance based on the following information:\n\nInput:\n{input_text}\n\n### Response:\n{output_text}"

###################################################################
# 7. Set Up the Training Arguments (Mac-optimized)
###################################################################
output_dir = "../outputs"
final_checkpoint_dir = os.path.join(output_dir, "final_checkpoint")
os.makedirs(final_checkpoint_dir, exist_ok=True)

# Adjust training arguments for Mac
if platform.system() == "Darwin":
    # Mac-optimized settings with aggressive memory management
    training_arguments = TrainingArguments(
        output_dir=output_dir,
        per_device_train_batch_size=1,  # Very small batch size for memory efficiency
        gradient_accumulation_steps=8,  # Increase to maintain effective batch size
        optim="adamw_torch",  # Use torch optimizers on Mac
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        save_strategy="epoch",
        logging_steps=5,  # More frequent logging
        num_train_epochs=3,
        fp16=False,  # Disable fp16 on Mac
        bf16=False,  # Disable bf16 on Mac
        push_to_hub=False,
        report_to="none",
        eval_strategy="epoch",
        dataloader_pin_memory=False,  # Disable for MPS
        remove_unused_columns=False,
        dataloader_num_workers=0,  # Disable multiprocessing for MPS
        save_steps=500,  # Save more frequently
        eval_steps=500,
        max_grad_norm=1.0,  # Gradient clipping for stability
        warmup_steps=100,
        weight_decay=0.01,
    )
else:
    # Original settings for other platforms
    training_arguments = TrainingArguments(
        output_dir=output_dir,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=2,
        optim="paged_adamw_32bit" if use_fp16 else "adamw_torch",
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        save_strategy="epoch",
        logging_steps=10,
        num_train_epochs=3,
        fp16=use_fp16,
        push_to_hub=False,
        report_to="none",
        eval_strategy="epoch",
    )

###################################################################
# 8. Initialize the Trainer (Memory Optimized)
###################################################################
print("Initializing trainer...")

# Clear memory before initializing trainer
clear_memory()

# Use even smaller max sequence length for Mac
max_seq_len = 256 if platform.system() == "Darwin" else 512

trainer = SFTTrainer(
    model=model,
    args=training_arguments,
    train_dataset=dataset["train"],
    eval_dataset=dataset["validation"],
    formatting_func=formatting_func,
    tokenizer=tokenizer,
    max_seq_length=max_seq_len,  # Smaller sequence length for Mac
    packing=False,  # Disable packing for memory efficiency
)

###################################################################
# 9. START TRAINING!
###################################################################
print("Starting training...")
print(f"Platform: {platform.system()}")
print(f"Device: {device}")
print(f"Compute dtype: {compute_dtype}")
print(f"FP16: {use_fp16}")
print(f"Max sequence length: {max_seq_len}")
print(f"LoRA rank: {lora_r}")

if platform.system() == "Darwin":
    print("🍎 Mac Memory Optimizations:")
    print("   - Batch size: 1")
    print("   - Gradient accumulation: 8")
    print("   - Sequence length: 256")
    print("   - LoRA rank: 8")
    print("   - MPS memory limit: 70%")

# Clear memory before training
clear_memory()

try:
    trainer.train()
    print("Training finished.")
except RuntimeError as e:
    if "out of memory" in str(e).lower():
        print(f"❌ Out of memory error: {e}")
        print("\n🔧 Try these solutions:")
        print("1. Reduce batch size further (set per_device_train_batch_size=1)")
        print("2. Increase gradient accumulation steps")
        print("3. Use smaller sequence length (max_seq_length=128)")
        print("4. Use smaller LoRA rank (r=4)")
        print("5. Close other applications to free memory")
        print("6. Restart Python to clear memory leaks")
        raise
    else:
        raise

###################################################################
# 10. SAVE THE TRAINED ADAPTERS
###################################################################
print("Saving final adapter weights...")

# Clear memory before saving
clear_memory()

trainer.model.save_pretrained(final_checkpoint_dir) 
tokenizer.save_pretrained(final_checkpoint_dir)

# Final memory cleanup
clear_memory()

print(f"✅ Training complete! Adapters saved to '{final_checkpoint_dir}'")
print("🧠 Memory cleared and cleanup completed")
