import json

old_messages = [
    {'message': '678675'},
    '{"Chat GPT": "It seems like you\'ve provided a large number. If you\'d like to share something specific or have a question related to the numbers, I\'m here to help."}',
    '{"message": "678675"}',
    '{"Chat GPT": "It seems like you\'re providing a large number. If you\'d like to know something specific about this number or would like assistance with a particular task, feel free to ask!"}'
]

# Normalize old messages
normalized_messages = []

for m in old_messages:
    # Convert JSON string to dict if necessary
    if isinstance(m, str):
        try:
            m = json.loads(m)
        except:
            continue  # skip invalid JSON

    # Determine role
    if "message" in m:
        role = "user"
        content = m["message"]
    elif "Chat GPT" in m:
        role = "assistant"
        content = m["Chat GPT"]
    else:
        continue  # skip unknown format

    normalized_messages.append({
        "role": role,
        "content": content
    })

# Append the new user message
new_message = "My new message here"
normalized_messages.append({
    "role": "user",
    "content": new_message
})

# Build Ollama request body
body = {
    "model": "llama3.2:1b",
    "messages": normalized_messages,
    "stream": True
}

print(json.dumps(body, indent=2))