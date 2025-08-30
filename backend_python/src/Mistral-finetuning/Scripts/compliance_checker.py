# scripts/compliance_checker.py
import pandas as pd
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    pipeline
)
from peft import PeftModel, PeftConfig
import torch
import re  # Regular expressions for parsing the output
import ast # For safely evaluating stringified lists

# 1. Configuration
INPUT_CSV_PATH = "../data/to_analyze.csv"
OUTPUT_CSV_PATH = "../outputs/compliance_report.csv"
PEFT_MODEL_ID = "../outputs/final_checkpoint" # Path to your saved adapters
BASE_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"

# 2. Load the base model and tokenizer with 4-bit quantization
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)
base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    quantization_config=bnb_config,
    device_map="auto",
    trust_remote_code=True,
)
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
tokenizer.pad_token = tokenizer.eos_token

# 3. Load the fine-tuned LoRA adapters onto the base model
model = PeftModel.from_pretrained(base_model, PEFT_MODEL_ID)

# 4. Create a text generation pipeline
text_generation_pipe = pipeline(
    task="text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=512,  # Longer output to fit all structured data
    temperature=0.1,     # Low temperature for more deterministic, factual outputs
    do_sample=True,
    return_full_text=False,  # Don't repeat the prompt in the output
)

# 5. Define the system prompt and output format instruction
# This is CRUCIAL for getting structured output.
system_prompt = """
You are a compliance analyst AI. Analyze the provided feature description against the following geo-specific regulations:
1. EU Digital Service Act (DSA)
2. California state law - Protecting Our Kids from Social Media Addiction Act
3. Florida state law - Online Protections for Minors
4. Utah state law - Utah Social Media Regulation Act
5. US law on reporting child sexual abuse content to NCMEC

Your output MUST be structured exactly as follows. Do not write any other text or explanations:

Flag: <Yes/No/Needs human review>
Confidence: <score between 0.0 and 1.0>
Reasoning: <2-3 sentence concise explanation>
Related Regulations: <Python list of relevant regulation names, e.g., ["DSA", "Florida law"] or []>
Evidence: <Short quote from the input text and the specific regulation clause it might violate or align with>
"""

# 6. Function to create a prompt for each input text
def create_prompt(user_input):
    return f"""<s>[INST] {system_prompt}

### Feature Description to Analyze:
{user_input} [/INST]
"""

# 7. Function to parse the model's output into a dictionary
def parse_output(raw_output):
    # Initialize with default values in case parsing fails
    result = {
        'flag': 'Needs human review',
        'confidence': 0.0,
        'reasoning': 'Could not parse model output.',
        'related_regulations': [],
        'evidence': 'N/A'
    }
    
    try:
        # Use regex to find each section
        flag_match = re.search(r'Flag:\s*(.+)', raw_output)
        confidence_match = re.search(r'Confidence:\s*([0-9.]+)', raw_output)
        reasoning_match = re.search(r'Reasoning:\s*(.+?)(?=Related Regulations:|Evidence:|$)', raw_output, re.DOTALL)
        regs_match = re.search(r'Related Regulations:\s*(.+)', raw_output)
        evidence_match = re.search(r'Evidence:\s*(.+)', raw_output)
        
        if flag_match:
            result['flag'] = flag_match.group(1).strip()
        if confidence_match:
            result['confidence'] = float(confidence_match.group(1))
        if reasoning_match:
            result['reasoning'] = reasoning_match.group(1).strip()
        if regs_match:
            # Safely evaluate the string like "['DSA', 'California law']" into a Python list
            regs_str = regs_match.group(1).strip()
            try:
                result['related_regulations'] = ast.literal_eval(regs_str)
            except (ValueError, SyntaxError):
                # If eval fails, just keep it as a string
                result['related_regulations'] = regs_str
        if evidence_match:
            result['evidence'] = evidence_match.group(1).strip()
            
    except Exception as e:
        print(f"Error parsing output: {e}. Raw output was: {raw_output}")
    
    return result

# 8. Main execution
if __name__ == "__main__":
    # Load the input CSV
    print("Loading input data...")
    df_input = pd.read_csv(INPUT_CSV_PATH)
    
    results = []
    
    # Process each row
    for index, row in df_input.iterrows():
        print(f"Analyzing row {index+1}/{len(df_input)}...")
        user_input = row['text_to_analyze']
        
        # Create the full prompt
        full_prompt = create_prompt(user_input)
        
        # Generate the model's response
        output = text_generation_pipe(full_prompt)
        generated_text = output[0]['generated_text']
        
        # Parse the structured response
        parsed_result = parse_output(generated_text)
        
        # Add the original input ID and text to the result
        parsed_result['id'] = row['id']
        parsed_result['input_text'] = user_input
        
        results.append(parsed_result)
    
    # Convert the list of results into a DataFrame
    df_output = pd.DataFrame(results)
    # Reorder columns for clarity
    df_output = df_output[['id', 'input_text', 'flag', 'confidence', 'reasoning', 'related_regulations', 'evidence']]
    
    # Save to CSV
    df_output.to_csv(OUTPUT_CSV_PATH, index=False)
    print(f"Analysis complete! Report saved to: {OUTPUT_CSV_PATH}")
    print(df_output.head()) # Preview the results