# scripts/inference.py
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    pipeline
)
from peft import PeftModel, PeftConfig
import torch

# 1. Path to the saved adapters
peft_model_id = "../outputs/final_checkpoint"

# 2. Load the base model again (same as during training)
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)
base_model = AutoModelForCausalLM.from_pretrained(
    "mistralai/Mistral-7B-Instruct-v0.2",
    quantization_config=bnb_config,
    device_map="auto",
    trust_remote_code=True,
)

# 3. Load the tokenizer
tokenizer = AutoTokenizer.from_pretrained("mistralai/Mistral-7B-Instruct-v0.2")
tokenizer.pad_token = tokenizer.eos_token

# 4. Wrap the base model with the trained PEFT adapters
model = PeftModel.from_pretrained(base_model, peft_model_id)

# 5. Create a text generation pipeline for easy interaction
pipe = pipeline(
    task="text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=256,
    temperature=0.7,
    top_p=0.95,
    repetition_penalty=1.15
)

# 6. Create a prompt in the same format you used for training
instruction = "Classify this transaction and explain your reasoning."
user_input = "Starbucks Coffee, New York, NY, $5.75"

prompt = f"### Instruction:\n{instruction}\n\n### Input:\n{user_input}\n\n### Response:\n"

# 7. Generate a response!
result = pipe(prompt)
print(result[0]['generated_text'])