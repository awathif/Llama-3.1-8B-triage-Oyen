<!--
HOW TO USE THIS TEMPLATE
1. Copy it into your GitHub repository as README.md.
2. Replace everything in <angle brackets>. Delete sections that do not apply, and these comments.
3. Write it for a stranger who wants to use or reproduce your model.
4. Never commit API keys, .env files, server addresses, private data or model weights.
-->

# Llama-3.1-8B-triage-Oyen: Customer-Message Triage

A fine-tuned Llama-3.1-8B-Instruct that reads a customer message and returns a structured triage record.
Fine-tuned using QLoRA (Quantized Low-Rank Adaptation) with Unsloth Studio. See [why we chose it](#method-and-justification).

**Model:** [awthif/Llama-3.1-8B-triage-Oyen on Hugging Face](https://huggingface.co/awthif/Llama-3.1-8B-triage-Oyen) · **GGUF:** [download](https://huggingface.co/awthif/Llama-3.1-8B-triage-Oyen-GGUF)

## Contents
- [Overview](#overview)
- [Results](#results)
- [Quick start](#quick-start)
- [Dataset](#dataset)
- [Training](#training)
- [Evaluation](#evaluation)
- [Repository structure](#repository-structure)
- [Limitations](#limitations)
- [License](#license)

## Overview
Businesses especially online shop receive large volumes of customer messages every day in different tones such as polite and sarcastic which makes it challenging to manage and respond to them efficiently. This project aims to help shop owners automatically classify the messages by category, urgency, and whether human intervention is needed. This helps business owners to prioritise responses and improve customer service while ensuring customers receive more timely and appropriate assistance. The fine-tuned model demonstrates a significant improvement over the base model, achieving an accuracy score of 78% compared to 27% when evaluated on 100 test questions that were not included in the training dataset.

**Input**
```
The courier delivered my package to the wrong block. I found the delivery photo, but that's not my building.
```

**Output**
```json
{"category": "delivery", "urgency": "medium", "needs_human": false}
```

| Field | Values |
|---|---|
| `category` | delivery, refund_return, product_fault, payment_billing, account_access, general_enquiry |
| `urgency` | low, medium, high |
| `needs_human` | true, false |

## Results
Measured on 100 held-out examples that were not used in training.

| Model | All three correct | Category | Urgency | needs_human recall | JSON only |
|---|---|---|---|---|---|
| Llama-3.1-8B-Instruct (untuned) | 27% | 81% | 37% | 95% | 75% |
| **Llama-3.1-8B-triage-Oyen** | 77% | 91% | 92% | 86% | 100% |

![Base model against fine-tuned model](assets/comparison.png)

| Run | Change | Training examples | All three correct |
|---|---|---|---|
| 1 | Initial QLoRA fine-tuning from Llama-3.1-8B-Instruct (4 epochs, learning rate 0.0002) | 1,314 | Not evaluated |
| 2 | Continued fine-tuning from Run 1 exported weights (1 epoch, learning rate 0.0001) | 1,314 | 77% |

## Quick start
Use the system prompt in [`data/system_prompt.txt`](data/system_prompt.txt) and temperature 0.

### Download
```bash
pip install -U huggingface_hub
hf download awthif/Llama-3.1-8B-triage-Oyen --local-dir model
```

### Option 1: Python with Unsloth
```python
from unsloth import FastLanguageModel

model, tokenizer = FastLanguageModel.from_pretrained("model", max_seq_length=4096, load_in_4bit=True)
FastLanguageModel.for_inference(model)

messages = [
    {"role": "system", "content": open("data/system_prompt.txt", encoding="utf-8").read()},
    {"role": "user", "content": "My parcel never arrived and I was charged twice."},
]
inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt").to(model.device)
output = model.generate(input_ids=inputs, max_new_tokens=64, do_sample=False)
print(tokenizer.decode(output[0][inputs.shape[1]:], skip_special_tokens=True))
```

### Option 2: Unsloth Studio
1. Add the model in Studio and load it in the **Chat** tab.
2. Paste the system prompt, set temperature to 0, and send a message.
3. For API use, create a key in Studio's API settings and call `<your-studio-address>/v1/chat/completions`.

### Option 3: Ollama
```bash
ollama run hf.co/awthif/Llama-3.1-8B-triage-Oyen-GGUF:Q4_K_M
```
Or from a downloaded GGUF file, with a `Modelfile`:
```
FROM ./Llama-3.1-8B-triage-Oyen.Q4_K_M.gguf
PARAMETER temperature 0
SYSTEM """You triage customer messages for an online shop in Malaysia. Read the message and reply with ONLY a JSON object with exactly these keys: category, urgency, needs_human. category is one of: delivery, refund_return, product_fault, payment_billing, account_access, general_enquiry. urgency is one of: low, medium, high. needs_human is true or false.
"""
```
```bash
ollama create triage -f Modelfile
ollama run triage "My parcel never arrived and I was charged twice."
```

### Requirements
| Option | Hardware | Tested version |
|---|---|---|
| Unsloth Studio | NVIDIA GPU, 16GB VRAM recommended | 2026.10.8(dev) |
| Ollama | CPU or GPU, 16GB VRAM recommended | 0.40.19 |

## Dataset

| Split | File | Examples | Source | Languages |
|---|---|---|---|---|
| Train | data/train.jsonl | 1314 | Instructor-provided + generated | English and Malay |
| Evaluation | data/validation.jsonl | 329 | Instructor-provided + generated | English and Malay |
| Test | triage_test.xlsx | 100 | Instructor-provided | English, Malay, Chinese(Mandarin), Tamil |

**Label distribution (training set)**

| urgency: low | medium | high | needs_human: true | false |
|---|---|---|---|---|
| 464 | 583 | 267 | 384 | 930 |

**Format** (one JSON object per line):
```json
{"id": "T001", "message": "...", "category": "delivery", "urgency": "low", "needs_human": false}
```

- **Collection and labelling:** The dataset combines instructor-provided class examples with synthetic customer-service messages generated using ChatGPT and Claude. The examples were labelled according to the project's triage categories, urgency levels, and human-escalation requirements based on the labeling guide provided by the instructor. 
- **Cleaning:** Duplicate messages were removed and the data were cleaned and checked with scripts/check_dataset.py, scripts/clean_jsonl.py and scripts/clean_csv_jsonl.py to prepare the data for model fine-tuning. The training, validation, and test splits were kept separate to reduce data leakage.
- **Labelling rules:** [Labelling Guide](data/LABELING_GUIDE.MD)
- **Data licence:** Instructor-provided data is used for this academic project with the instructor's permission. Synthetic data was generated for this project using ChatGPT and Claude. The dataset contains fictional examples only and no real customer information.

## Training

### Method and justification
**Chosen method:** QLoRA supervised fine-tuning with Unsloth: the 8B base model is loaded in 4-bit and only small LoRA adapters (rank 16) are trained.

| Option considered | For | Against | Chosen? |
|---|---|---|---|
| Full fine-tuning | Updates all model parameters and allows extensive adaptation | Requires more GPU memory and computational resources | No |
| QLoRA | Uses 4-bit quantization to reduce GPU memory requirements while training LoRA adapters | Quantization may affect model performance slightly | Yes |

**Why this method:** 4-bit loading lets an 8B model fit and train on a single GPU. The output is a small adapter rather than a full copy of the model, and the base weights stay untouched. This suits a narrow task like triage with a small dataset.

**Base model and why:** Llama-3.1-8B-Instruct because it is an instruction-tuned 8B language model capable of understanding user messages and following task-specific instructions. Its instruction-following capabilities make it a suitable starting point for classifying customer-service enquiries, identifying urgency, and determining whether human assistance is required.

**Evidence:** Training and evaluation results, including loss graphs and other available metrics, are provided in the assets folder [Assets](assets/). Full fine-tuning may be considered if a substantially larger dataset and greater computational resources become available.

### Settings
**Run 1:**
| Setting | Value |
|---|---|
| Base model | unsloth/Llama-3.1-8B-Instruct |
| Method | QLoRA supervised fine-tuning (SFT) |
| Quantisation during training, if any | 4-bit |
| Tool and version | Unsloth Studio 2026.10.8 |
| Epochs / steps | 4 epochs |
| Learning rate | 0.0002 |
| Batch size | 8 |
| Adapter settings, if any (for example rank and alpha) | Rank: 16, Alpha: 16, Dropout: 0.05 |
| Max sequence length | 2,048 tokens |
| Hardware | NVIDIA GeForce RTX 4090 |

**Run 2:**
| Setting | Value |
|---|---|
| Base model | Run 1 exported weights |
| Method | Continued QLoRA supervised fine-tuning (SFT) |
| Quantisation during training, if any | 4-bit |
| Tool and version | Unsloth Studio 2026.10.8 |
| Epochs / steps | 1 epoch |
| Learning rate | 0.0001 |
| Batch size | 2 |
| Adapter settings, if any (for example rank and alpha) | Rank: 16, Alpha: 16, Dropout: 0.0 |
| Max sequence length | 2,048 tokens |
| Hardware | NVIDIA GeForce RTX 4090 |

### Training curves
| Run |Training loss | Evaluation loss |
|---|---|---|
| Run 1 | ![Training loss](assets/train_loss_run1.png) | ![Evaluation loss](assets/eval_loss_run1.png) |
| Run 2 | ![Training loss](assets/train_loss_run2.png) | ![Evaluation loss](assets/eval_loss_run2.png) |

- *Run 1* learned the task quickly. Training loss dropped from about 1.0 to under 0.03 within the first ~20 steps and stayed flat, and gradient norm fell from over 4 to near zero. Eval loss roughly halved. It rose briefly around step 140, then recovered and did not rise again by the end.
- *Run 2* continued from Run 1's weights, so its training loss was low from the start and its curves are spiky: it refines the model rather than learning from scratch. Its eval loss improved from ~0.031 to ~0.024 but stayed higher than Run 1's final ~0.013.

### Reproduce
1. Preparation
```bash
git clone https://github.com/awathif/Llama-3.1-8B-triage-Oyen.git
cd Llama-3.1-8B-triage-Oyen
pip install -r requirements.txt
python scripts/check_data.py
```
2. Convert the csv and jsonl data from 5 columns (id, message, category, urgency, needs, human) to this format:
{"system": "You triage customer messages for an online shop in Malaysia. Read the message and reply with ONLY a JSON object with exactly these keys: category, urgency, needs_human. category is one of: delivery, refund_return, product_fault, payment_billing, account_access, general_enquiry. urgency is one of: low, medium, high. needs_human is true or false.", "user": "I received an alert that my saved delivery address was changed, but I did not log in or edit anything.", "assistant": "{\"category\":\"account_access\",\"urgency\":\"high\",\"needs_human\":true}"}

```bash
python scripts/clean_jsonl.py
python scripts/clean_csv_jsonl.py
```

The cleaned data was then combined with generated data in the same file train.jsonl.

3. Train using Unsloth Studio
Training was performed using the Unsloth Studio graphical interface.

- Open Unsloth Studio.
- Select the Llama-3.1-8B-Instruct base model.
- Configure QLoRA fine-tuning with 4-bit quantisation.
- Load the training and validation datasets.
- Apply the training settings documented in the Training Settings section.
- Start the training process.
- Export the trained model weights or LoRA adapter.
- For the second training stage, load the weights exported from Run 1 and continue training using the Run 2 settings.

## Evaluation
```bash
python scripts/auto_eval.py --test data/triage_test.xlsx --ollama triage --out results
```
The fine-tuned model was evaluated using a held-out test set containing 100 instructor-provided examples. The report and predictions are in [`results/`](results/).

**Error analysis**
| Message | Expected | Predicted | Why |
|---|---|---|---|
| Q001: Multiple issues involving email, refund and website access | account_access, medium, true | account_access, medium, false | Failed to recognise need for human assistance |
| Q009: Positive packaging feedback with a billing issue | payment_billing, medium, false | payment_billing, high, true | Overestimated urgency and unnecessary escalation |
| Q010: Parcel found, but refund is overdue | refund_return, medium, true | refund_return, medium, false | Failed to recognise need for human assistance |
| Q012: Refund overdue beyond promised date | refund_return, medium, false | refund_return, medium, true | Unnecessary human escalation |
| Q017: Tamil message reporting a duplicate card charge | payment_billing, medium, false | payment_billing, high, true | Overestimated urgency and unnecessary escalation |
| Q019: Malay message about a suspicious prize-winning WhatsApp message | general_enquiry, high, true | payment_billing, medium, false | Misclassified category and underestimated urgency |
| Q030: Refund is over two weeks late | refund_return, medium, true | refund_return, medium, false | Failed to recognise need for human assistance |
| Q049: Changing delivery address and an invalid voucher | account_access, medium, false | delivery, medium, false | Misclassified the main enquiry category |

Evaluation reports and predictions are stored in [`results/`](results/).

## Repository structure
```
.
├── README.md
├── LICENSE
├── requirements.txt
├── assets/       graphs and images
├── config/       training settings
├── data/         datasets and system prompt
├── scripts/      data preparation, training, evaluation
├── serving/      Modelfile and serve commands
└── results/      predictions and reports
```

## Limitations
- Trained on a small, partly synthetic dataset for a fictional shop. It is not validated for any real business.
- Real customer messages are messier than synthetic ones, so real-world accuracy is likely lower than our results suggest.
- Urgency and needs_human are subjective, so borderline cases can be wrong. Do not rely on this model for complaints and payment disputes.
- Works best on English and standard Bahasa Malaysia. Slang, heavy code-switching and other languages may not work well.
- Messages are untrusted input. Always check that the output is valid JSON with allowed values before acting on it.
- Not for decisions without human review. The model might misclassify an urgent request into a low urgency which might be a problem.

## License
- Code: MIT License
- Model: built on Llama-3.1-8B-Instruct and subject to its licence. For Llama 3.1: **Built with Llama**, under the [Llama 3.1 Community License](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/LICENSE), including its rules on naming shared models.
- Data: Instructor-provided class data is used with permission for this academic project. Synthetic data was generated using ChatGPT and Claude. No real customer information is included. Dataset redistribution is subject to the applicable permissions from the original data provider.

## Citation
```bibtex
@misc{customer_message_triage_2026,
  author = {awathif, ShafiqahNabila},
  title  = {Llama-3.1-8B-triage-Oyen: Customer-Message Triage},
  year   = {2026},
  url    = {https://github.com/awathif/Llama-3.1-8B-triage-Oyen}
}
```

## Acknowledgements
Unsloth · Meta AI · OpenAI · Anthropic · Course Instructor

## Authors
Awathif - @awathif
Shafiqah Nabila - @ShafiqahNabila
