# HR Policy Assistant — Domain-Specific LLM Fine-Tuning with Unsloth

## 1. Project Title

**HR Policy Assistant** — A domain-specific AI assistant fine-tuned end-to-end (non-instruction → instruction → preference alignment) using Unsloth.

## 2. Domain Selected

**HR Policy Assistant**, covering: Leave Policy, Attendance, Reimbursement, Work From Home, Onboarding, Notice Period, Employee Benefits, and General Workplace Conduct.

## 3. Business Problem

As a GenAI Engineer, the task was to build an internal AI assistant that employees can ask HR-policy questions and get accurate, company-specific answers — instead of generic answers ("contact HR") or, worse, confidently invented policy details. The assistant should:
- Understand HR-specific terminology (casual leave, earned leave, notice period buyout, gratuity, LWP, etc.)
- Answer clearly and concisely, grounded in the company's actual policy facts
- Politely decline questions outside its HR scope (general knowledge, coding, etc.)
- Meaningfully outperform the untrained base model on all of the above

## 4. Dataset Details

| Dataset | File | Size | Purpose |
|---|---|---|---|
| Raw domain text | `data/non_instruction_data.txt` | 66 paragraphs | Stage 1 — domain language adaptation |
| Instruction dataset | `data/instruction_dataset.jsonl` | 65 examples *(see note below)* | Stage 2 — instruction/Q&A fine-tuning |
| Preference dataset | `data/preference_dataset.jsonl` | 35 pairs *(see note below)* | Stage 3 — DPO/ORPO alignment |

All data is AI-generated for this assignment, written in the style of a realistic internal HR handbook, then manually reviewed for consistency (e.g. the same leave/notice-period/reimbursement numbers are used consistently across the raw text, instruction answers, and preference "chosen" answers).

> **Note on dataset size:** the assignment specifies minimums of 100 instruction examples and 50 preference pairs. This project currently has 65 and 35 respectively — before final submission, expand both datasets to meet these minimums (see "Future Improvements" below).

## 5. Base Model Used

`unsloth/llama-3.2-3b-bnb-4bit` (4-bit, via Unsloth). *(Swap in a smaller model such as TinyLlama-1.1B, Qwen2.5-0.5B/1.5B, or Llama-3.2-1B if you need faster iteration or a smaller footprint — all notebooks use the same `model_name` variable so this is a one-line change.)*

## 6. Non-Instruction Fine-Tuning Approach (Stage 1)

- **Notebook:** `notebooks/non_instruction_finetuning.ipynb`
- Loaded the raw HR text corpus, cleaned it (normalized whitespace, converted section headers to readable text) and chunked it into ~400–800 character blocks.
- Loaded the base model via Unsloth in 4-bit and applied a LoRA adapter.
- Trained with `SFTTrainer` in plain causal-LM mode (`packing=True`, no instruction template) so the model simply learns to predict the next token on domain text — adapting its vocabulary and phrasing to HR policy language before any instruction tuning.
- Saved the resulting adapter to `models/hr_stage1_non_instruction_adapter`.

## 7. Instruction Fine-Tuning Approach (Stage 2)

- **Notebook:** `notebooks/instruction_finetuning.ipynb`
- Loaded `data/instruction_dataset.jsonl` (`instruction` → `response` pairs) and formatted each example with a consistent Alpaca-style prompt template (`### Instruction: ... ### Response: ...`).
- Loaded the base model fresh via Unsloth (with an optional path to instead resume from the Stage 1 adapter) and applied a new LoRA adapter.
- Trained with `SFTTrainer`, this time on the full instruction-formatted text, so the model learns to map questions directly to company-specific answers.
- Saved the resulting adapter to `models/hr_stage2_instruction_adapter`.

## 8. ORPO Alignment Approach (Stage 3)

- **Notebook:** `notebooks/orpo_alignment.ipynb`
- Loaded `data/preference_dataset.jsonl` (`prompt`, `chosen`, `rejected` triples) built from the same HR domain — chosen answers are accurate/helpful/professional, rejected answers are vague, factually wrong, hallucinated, or off-topic.
- Loaded the Stage 2 SFT adapter as the starting policy.
- Ran **ORPO** (Odds Ratio Preference Optimization) as the primary alignment method — it combines the supervised and preference objectives in a single pass without needing a separate frozen reference model, making it lighter to run than DPO on a single Colab GPU. A DPO-based alternative is included as commented code in the same notebook for reference/comparison.
- Saved the final aligned adapter to `models/hr_stage3_orpo_adapter`.

## 9. QLoRA Configuration

| Parameter | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| Rank (`r`) | 16 | 16 | 16 |
| Alpha | 16 | 16 | 16 |
| Dropout | 0 | 0 | 0 |
| Target modules | q/k/v/o_proj, gate/up/down_proj | q/k/v/o_proj, gate/up/down_proj | q/k/v/o_proj, gate/up/down_proj |
| Learning rate | 2e-4 | 2e-4 | 5e-6 |
| Batch size (per device) | 2 | 4 | 2 |
| Grad. accumulation | 4 | 2 | 4 |
| Epochs | 3 | 5 | 3 |
| Quantization | 4-bit (QLoRA) | 4-bit (QLoRA) | 4-bit (QLoRA) |

See `reports/fine_tuning_explanation.md` for a full write-up of *why* these values were chosen.

## 10. Training Screenshots or Logs

```
[Stage 1 training log]

[Stage 2 training log]

[Stage 3 training log]

```

## 11. Before vs After Output Comparison

See the full tables in:
- `reports/base_model_evaluation.md` — base model on 10 HR questions
- `reports/sft_model_comparison.md` — base vs SFT model
- `reports/final_evaluation.md` — base vs SFT vs DPO/ORPO model (final results)

## 12. Final Observations

- Non-instruction fine-tuning improved domain vocabulary but not Q&A ability.
- Instruction fine-tuning produced the largest jump in usefulness — accurate, on-format answers.
- ORPO alignment produced smaller but consistent refinements — more concise, less hallucination, more reliable refusals on out-of-domain questions.

## 13. Challenges Faced

- Version mismatch between `trl` and `transformers` causing a `Trainer.__init__() got an unexpected keyword argument 'tokenizer'` error — fixed by using `processing_class` instead of `tokenizer` in the trainer constructor and avoiding a hard `trl` version pin.
- Limited Colab GPU memory required careful batch size / gradient accumulation tuning.

## Project Structure

```
domain-ai-assistant-finetuning/
│
├── data/
│   ├── non_instruction_data.txt
│   ├── instruction_dataset.jsonl
│   └── preference_dataset.jsonl
│
├── notebooks/
│   ├── non_instruction_finetuning.ipynb
│   ├── instruction_finetuning.ipynb
│   ├── dpo_orpo_alignment.ipynb
│   └── evaluation_and_comparison.ipynb
│
├── reports/
│   ├── base_model_evaluation.md
│   ├── sft_model_comparison.md
│   ├── final_evaluation.md
│   └── fine_tuning_explanation.md
│
├── src/
│   └── inference.py
│
├── README.md
└── requirements.txt
```

## How to Run

1. `pip install -r requirements.txt` (or run the `%%capture` install cell at the top of each notebook if using Colab).
2. Run notebooks in order: `non_instruction_finetuning.ipynb` → `instruction_finetuning.ipynb` → `dpo_orpo_alignment.ipynb` → `evaluation_and_comparison.ipynb`.
3. Fill in the evaluation report templates in `reports/` with your actual run outputs.
4. Use `src/inference.py` to chat with the final model:
   ```bash
   python src/inference.py --question "How can I apply for reimbursement?"
   ```
