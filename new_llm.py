from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# 1. Load
model_id = "microsoft/phi-2"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="auto"
)

# 2. Chat loop with history
system_prompt = "You are a helpful, concise assistant that answers conversationally."
history = []  # will hold tuples of (user, assistant)

print("Chat with the model! (type 'exit' to quit)\n")

while True:
    user_input = input("You: ")
    if user_input.strip().lower() == "exit":
        break

    # append user turn
    history.append(("User", user_input))

    # build the full prompt
    prompt = system_prompt + "\n"
    for role, text in history:
        prompt += f"{role}: {text}\n"
    prompt += "Assistant:"

    # tokenize and generate
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    output_ids = model.generate(
        **inputs,
        max_new_tokens=100,
        temperature=0.7,
        top_p=0.9,
        pad_token_id=tokenizer.eos_token_id,
        eos_token_id=tokenizer.eos_token_id,  # stop when model emits EOS
        do_sample=True
    )

    # decode *only* the new tokens
    response = tokenizer.decode(
        output_ids[0][ inputs["input_ids"].shape[-1] : ],
        skip_special_tokens=True
    ).strip()

    # print & save assistant turn
    print(f"Assistant: {response}\n")
    history.append(("Assistant", response))
