import json,requests
body = {
"model": "llama3.2:1b",
"messages": [
    {
    "role": "user",
    "content": "hello"
    }
],
"stream":True
}
response = requests.request("POST", "http://localhost:11434/api/chat", json = body,stream=True)
# print(response.json(),response.json().get("message").get("content"))
for line in response.iter_lines():
    if line:
        try:
                decoded_line = line.decode('utf-8')
                json_chunk = json.loads(decoded_line)
                print(json_chunk)
                if json_chunk.get("done"):
                    break
                # Extract and print the content from each chunk
                # if 'message' in json_chunk and 'content' in json_chunk['message']:
                #     print(json_chunk['message']['content'], end='', flush=True)

        except json.JSONDecodeError:
                # Handle cases where a line might not be a complete JSON object
                pass