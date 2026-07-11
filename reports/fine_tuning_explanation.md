# Fine-Tuning Explanation — LoRA, QLoRA, Non-Instruction FT, SFT, and DPO/ORPO

## 1. Why Full Fine-Tuning Is Expensive

Full fine-tuning updates **every parameter** in the model. For a 3B-parameter model, that means storing and updating 3 billion weights, plus optimizer states (Adam keeps two extra numbers per weight for momentum and variance), plus gradients — roughly 4x the model size in memory just for training state, on top of the model itself. For a 3B model in fp16/bf16, that can mean well over 40–50GB of GPU memory, which is far beyond a free-tier Colab GPU (T4/L4, 16GB). It also requires far more compute per training step and produces a full new copy of the model per fine-tune, which is expensive to store and serve if you need multiple domain-specific variants.

## 2. What LoRA Does

**LoRA (Low-Rank Adaptation)** freezes all the original model weights and instead injects small, trainable "adapter" matrices alongside specific layers (typically the attention projections `q_proj`, `k_proj`, `v_proj`, `o_proj` and the MLP projections `gate_proj`, `up_proj`, `down_proj`). Instead of learning a full weight update `ΔW`, LoRA learns a low-rank decomposition `ΔW ≈ B·A`, where `A` and `B` are much smaller matrices (their "rank" `r` controls how small). Only `A` and `B` are trained; the original weights stay frozen. This cuts the number of trainable parameters from billions down to a few million, drastically reducing memory and compute needed for training, while the frozen base model still provides all its pretrained knowledge.

## 3. What QLoRA Does

**QLoRA** combines LoRA with **4-bit quantization** of the frozen base model. The base model's weights are loaded and stored in 4-bit precision (using techniques like NF4 quantization) instead of 16-bit, cutting the base model's memory footprint by roughly 4x. LoRA adapters are still trained in higher precision (16-bit) on top of this quantized base. The frozen 4-bit weights are de-quantized on-the-fly during the forward/backward pass, so training quality is largely preserved while memory usage drops sharply.

## 4. Why QLoRA Is Useful on Limited GPU

QLoRA is what makes it possible to fine-tune multi-billion-parameter models on a single consumer or free-tier GPU (e.g. a 16GB T4 in Google Colab). By quantizing the frozen base model to 4-bit and only training a small number of LoRA parameters in higher precision, QLoRA reduces both the static memory footprint (model weights) and the dynamic memory footprint (gradients/optimizer states only exist for the tiny adapter, not the full model). This is exactly what Unsloth optimizes further — it fuses and accelerates the QLoRA training path so it runs faster and with even lower memory overhead than a naive implementation, letting this entire project run end-to-end on a free Colab GPU.

## 5. What Is Non-Instruction Fine-Tuning?

Non-instruction fine-tuning (also called **continued pretraining** or domain-adaptive pretraining) trains the model on **raw, unstructured domain text** using the same objective the model was originally pretrained with: predicting the next token, given the previous tokens (causal language modeling). There is no "question → answer" structure — the model simply reads a stream of domain text (in this project, raw HR policy paragraphs) and learns the domain's vocabulary, phrasing, and factual associations (e.g. that "notice period" tends to co-occur with "60 days" or "90 days" in this company's documents). This stage does **not** teach the model to follow instructions or answer questions directly — it only shifts the model's underlying language distribution toward the target domain, which gives Stage 2 a better starting point.

## 6. What Is Instruction Fine-Tuning (SFT)?

Instruction fine-tuning, or **Supervised Fine-Tuning (SFT)**, trains the model on paired `(instruction, response)` examples, so it learns to map a user's question directly to a helpful, well-formed answer rather than merely continuing text. The prompt is formatted with a consistent template (in this project, an Alpaca-style `### Instruction: ... ### Response: ...` template), and the model is trained to produce the target `response` text following that template. This is the stage where the model actually becomes "an assistant" that answers questions in the expected format, rather than just a domain-flavored text completer.

## 7. What Is DPO / ORPO?

**DPO (Direct Preference Optimization)** and **ORPO (Odds Ratio Preference Optimization)** are **preference alignment** methods. Instead of training on single "correct" answers like SFT, they train on **pairs** of responses to the same prompt — a `chosen` (better) response and a `rejected` (worse) response — and adjust the model to increase the relative likelihood of generating chosen-style responses over rejected-style ones.

- **DPO** typically requires (or benefits from) a separately-trained SFT model as the starting policy, and implicitly uses a reference model (often a frozen copy of the SFT model) to keep the aligned model from drifting too far from it while it learns the preference signal.
- **ORPO** combines the SFT step and the preference-alignment step into a single training run/objective — it adds a preference-based penalty term (an odds-ratio between chosen and rejected likelihoods) directly on top of the standard supervised loss, without needing a separate reference model. This makes ORPO simpler and cheaper to run, which is why it's used as the primary Stage 3 method in this project's `dpo_orpo_alignment.ipynb` notebook (with a DPO-based alternative also provided).

## 8. Difference Between SFT and DPO/ORPO

| | SFT | DPO / ORPO |
|---|---|---|
| **Training signal** | Single correct/target response per prompt | Pair of responses per prompt: chosen vs rejected |
| **What it teaches** | *How* to produce a valid, on-format answer at all | *Which* of several valid-looking answers is actually better (more accurate, safer, less generic, better toned) |
| **Typical effect** | Biggest jump: model goes from "doesn't answer domain questions properly" to "answers domain questions in the right format and roughly right content" | Smaller, refinement-level jump: model becomes more consistent, more concise, less likely to hallucinate details, more reliable at declining out-of-scope questions |
| **Data needed** | `(instruction, response)` pairs | `(prompt, chosen, rejected)` triples |
| **Analogy** | Teaching someone the subject material | Teaching someone which of their own answers is the better one to give |

In short: **SFT teaches capability, DPO/ORPO teaches taste/preference on top of that capability.**

