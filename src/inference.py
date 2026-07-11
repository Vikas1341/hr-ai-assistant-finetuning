import argparse
import os

from unsloth import FastLanguageModel

MODEL_PATH = "Vikas134/hr_assistant_final_adapter"  # Hugging Face Hub adapter repo id
HF_TOKEN = os.environ.get("HF_TOKEN")  # only needed if the repo is private
MAX_SEQ_LENGTH = 1024
MAX_NEW_TOKENS = 200

ALPACA_PROMPT = """Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately answers the HR-related question as the company's HR Policy Assistant.

### Instruction:
{}

### Input:


### Response:
"""

_model = None
_tokenizer = None


def load_model(model_path: str = MODEL_PATH):    
    global _model, _tokenizer

    if _model is not None:
        return _model, _tokenizer

    print(f"Loading model from '{model_path}' (Hugging Face Hub) ...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_path,
        max_seq_length=MAX_SEQ_LENGTH,
        dtype=None,
        load_in_4bit=True,
        token=HF_TOKEN,  # None is fine for public repos
    )
    FastLanguageModel.for_inference(model)  # enable Unsloth's fast inference path

    _model, _tokenizer = model, tokenizer
    print("Model loaded successfully.")
    return _model, _tokenizer

def generate_answer(question: str, max_new_tokens: int = MAX_NEW_TOKENS) -> str:    
    model, tokenizer = load_model()

    prompt = ALPACA_PROMPT.format(question)
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

    output_tokens = model.generate(
        **inputs,
        max_new_tokens=max_new_tokens,
        do_sample=False,
        use_cache=True,
    )
    decoded = tokenizer.decode(output_tokens[0], skip_special_tokens=True)

    # Strip the prompt, keep only the model's response
    answer = decoded.split("### Response:")[-1].strip()
    return answer

def main():
    parser = argparse.ArgumentParser(description="HR Policy Assistant — inference script")
    parser.add_argument(
        "--question", "-q",
        type=str,
        default=None,
        help="Ask a single question and exit. If omitted, runs in interactive chat mode.",
    )
    parser.add_argument(
        "--model_path",
        type=str,
        default=MODEL_PATH,
        help="Hugging Face Hub adapter repo id (or local adapter path) of the fine-tuned model.",
    )
    args = parser.parse_args([]) # Pass an empty list to prevent argparse from parsing kernel arguments

    load_model(args.model_path)

    if args.question:
        answer = generate_answer(args.question)
        print(f"\nQ: {args.question}\nA: {answer}\n")
        return

    print("\nHR Policy Assistant — type your question (or 'exit' to quit)\n")
    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not question:
            continue
        answer = generate_answer(question)
        print(f"Assistant: {answer}\n")


if __name__ == "__main__": 
    main()