
# Serving the Model

Weights are not stored in this file. They can be found on Hugging Face:
<https://huggingface.co/shafiqahnabila/Llama-3.1-8B-triage-Oyen>

## Transformers + PEFT
See `scripts/auto_eval.py` or find the "How to use it" seciton of the model card on Hugging Face.

## vLLM (adapter on top of the base model)
```bash
vllm serve unsloth/Llama-3.1-8B-Instruct \
    --enable-lora \
    -- lora-modules triage=shafiqahnabila/Llama-3.1-8B-triage-Oyen
```
Then call the OpenAI-compatible endpoint with
`model="triage`, the system prompt from
`data/system_prompt.txt`, and temperature 0.

## Ollama (GGUF)
1. Download GGUF file from <https://huggingface.co/shafiqahnabila/Llama-3.1-8B-triage-Oyen-GGUF> into this folder.
2. Make sure the `FROM` line in `Modelfile` matches the file name.
3. `ollama create triage-oyen -f serving/Modelfile`
4. `ollama run triage-oyen "Saya tak boleh login ke akaun saya."`