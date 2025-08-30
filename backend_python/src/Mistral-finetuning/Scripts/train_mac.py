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
from dotenv import load_dotenv

load_dotenv()

hf_token = os.getenv("HF_TOKEN")
login(token=hf_token)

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
# 5. Configure the LoRA Adapters
###################################################################
peft_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
)
model = get_peft_model(model, peft_config)
model.print_trainable_parameters()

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
    # Mac-optimized settings
    training_arguments = TrainingArguments(
        output_dir=output_dir,
        per_device_train_batch_size=2,  # Smaller batch size for Mac
        gradient_accumulation_steps=4,  # Increase to maintain effective batch size
        optim="adamw_torch",  # Use torch optimizers on Mac
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        save_strategy="epoch",
        logging_steps=10,
        num_train_epochs=3,
        fp16=False,  # Disable fp16 on Mac
        bf16=False,  # Disable bf16 on Mac
        push_to_hub=False,
        report_to="none",
        eval_strategy="epoch",
        dataloader_pin_memory=False,  # Disable for MPS
        remove_unused_columns=False,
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
# 8. Initialize the Trainer
###################################################################
print("Initializing trainer...")
trainer = SFTTrainer(
    model=model,
    args=training_arguments,
    train_dataset=dataset["train"],
    eval_dataset=dataset["validation"],
    formatting_func=formatting_func,
    tokenizer=tokenizer,
    max_seq_length=512,  # Limit sequence length for memory efficiency
)

###################################################################
# 9. START TRAINING!
###################################################################
print("Starting training...")
print(f"Platform: {platform.system()}")
print(f"Device: {device}")
print(f"Compute dtype: {compute_dtype}")
print(f"FP16: {use_fp16}")

trainer.train()
print("Training finished.")

###################################################################
# 10. SAVE THE TRAINED ADAPTERS
###################################################################
print("Saving final adapter weights...")
trainer.model.save_pretrained(final_checkpoint_dir) 
tokenizer.save_pretrained(final_checkpoint_dir)
print(f"Training complete! Adapters saved to '{final_checkpoint_dir}'")
