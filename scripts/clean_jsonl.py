"""
To convert jsonl data in this format:
{"id": "T001", "message": "...", "category": "delivery", "urgency": "low", "needs_human": false}

to a jsonl data for model training in this format:
{"system": system_prompt, "user": "...", "assistant": "{\"category\":\"refund_return\",\"urgency\":\"medium\",\"needs_human\":false}"}

"""
import json

# System instruction
system_prompt = (
    "You triage customer messages for an online shop in Malaysia. "
    "Read the message and reply with ONLY a JSON object with exactly "
    "these keys: category, urgency, needs_human. "
    "category is one of: delivery, refund_return, product_fault, "
    "payment_billing, account_access, general_enquiry. "
    "urgency is one of: low, medium, high. "
    "needs_human is true or false."
)

# Input and output files
input_file = "data/train_raw.jsonl"
output_file = "data/train_data.jsonl"

# Convert dataset
with open(input_file, "r", encoding="utf-8") as infile, \
     open(output_file, "w", encoding="utf-8") as outfile:

    for line in infile:

        data = json.loads(line)

        cleaned_data = {
            "system": system_prompt,
            "user": data["user"],
            "assistant": json.dumps({
                "category": data["category"],
                "urgency": data["urgency"],
                "needs_human": data["needs_human"]
            }, separators=(",", ":"))
        }

        outfile.write(
            json.dumps(cleaned_data, ensure_ascii=False) + "\n"
        )

print("Conversion completed!")
print("Saved as:", output_file)