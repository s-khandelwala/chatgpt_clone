from flask import Flask, render_template, request, jsonify, json, Response
import database, requests
app = Flask(__name__)
@app.route("/")
def home():
     return render_template('index.html')
@app.route('/signup')
def signup():
    return render_template('signup.html')
@app.route('/login')
def login():
    return render_template('login.html')
@app.route('/chat')
def chat():
    return render_template('chat.html')
@app.route('/users/signup', methods=['POST'])
def signup_data():
     if request.is_json:
          data = request.json
          print(f"Received data: {data}")
          print(data["name"],data["username"],data["password"])
          userID = database.add_user(data["name"],data["username"],data["password"])
          if userID == "Username already exists":
               return jsonify({"message": "Username already exists"}), 200
          return jsonify([{"message": "Data received successfully!", "received_data": data},{"userID":userID}]), 200
     return jsonify({"error": "Request must be JSON"}), 400
@app.route('/users/login', methods=['POST'])
def login_data():
     if request.is_json:
          data = request.json
          print(f"Received data: {data}")
          print(data["username"],data["password"])
          result = database.check_login(data["username"],data["password"])
          print(result,len(result))
          if len(result)>=1:
               final_chatIDs = {}
               user_history = database.getChatsByUserID(result[0][0])
               print("user_history",user_history)
               for chat in user_history:
                    final_chatIDs[chat[0]] = chat[1]
               print(f"final_chatIDs: {final_chatIDs}")
               print("Login successful")
               return jsonify([{"message": "Correct Login",},{"userID":result[0][0],"userChats":final_chatIDs}]), 200
          else:
               return jsonify([{"message": "Incorrect Login"}]), 200
     return jsonify({"error": "Request must be JSON"}), 400
@app.route('/messages/chatname', methods=['POST'])
def get_chatname():
    if request.is_json:
        data = request.json
        print(f"Received data: {data}")
        chatname = data["message"]+" (Please provide a concise and relevant chat name for this query in UNDER 5 words, like something in chatgpt. DO NOT ANSWER THE QUESTION before or after the chat name, JUST PROVIDE THE CHAT NAME.)"
        print("chatname",chatname)
        chatName_body={
            "model": "llama3.2:1b",
            "prompt": chatname,
            "stream": False
        }
        response_chatname = requests.request("POST", "http://localhost:11434/api/generate", json = chatName_body,stream=False)
        print("chatnamebody",chatName_body)
        print("chatnameresponse",response_chatname.json())
        print("chatname",response_chatname.json()["response"])
        message_name=response_chatname.json()["response"]
        return jsonify({"ChatName": message_name,"Original Message":data["message"]}), 200
    else:
        return jsonify({"error": "Request must be JSON"})
@app.route('/messages/gethistory', methods=['POST'])
def get_history():
     if request.is_json:
          data = request.json
          print(f"Received data: {data}")
          chatID = data["chatID"]
          print("chatID",chatID)
          history = database.getHistory(chatID)
          return jsonify(history), 200
     return jsonify({"error": "Request must be JSON"}), 400
@app.route('/messages/message', methods=['POST'])
def receive_message():
     print("recieve_message")
     print("passed here")
     request_data=request.json
     chat_id = request_data["chatID"]
     print("chatID",chat_id,request_data)
     message = None
     message = request.json["message"]
     full_messages = []
     print(full_messages)
     json_prev_messages = database.getMessages(chat_id)
     if json_prev_messages:
          prev_messages = json.loads(json_prev_messages[0][0])
     else:
        #   chatname = message+" (Please provide a concise and relevant chat name for this query in under 5 words.)"
        #   print("chatname",chatname)
        #   chatName_body={
        #        "model": "llama3.2:1b",
        #        "prompt": chatname,
        #        "stream": False
        #   }
        #   response_chatname = requests.request("POST", "http://localhost:11434/api/generate", json = chatName_body,stream=False)
        #   print("chatnamebody",chatName_body)
        #   print("chatnameresponse",response_chatname.json())
        #   print("chatname",response_chatname.json()["response"])
        #   message_name=response_chatname.json()["response"]
        #   print(f"data: {json.dumps({'ChatName': message_name})}\n\n")
        #   yield json.dumps({"message":"hello"})
          prev_messages = []
     print(prev_messages)
     for m in prev_messages:
        if isinstance(m, str):
            try:
                m = json.loads(m)
            except:
                continue

        if "message" in m:
            full_messages.append({"role": "user", "content": m["message"]})
        elif "Chat GPT" in m:
            full_messages.append({"role": "assistant", "content": m["Chat GPT"]})
     # prev_messages = json.loads(json_prev_messages)
     # print(prev_messages)
     full_messages.append({"role": "user", "content": message})
     data = json.dumps({"message":message})
     print("recieve_message")
     print(f"Received data: {data}")
     body = {
        "model": "llama3.2:1b",
        "messages": full_messages,
        "stream": True
    }
     full_message = ""
     def generate():
          nonlocal full_message
        #   nonlocal chat_id
          response = requests.request("POST", "http://localhost:11434/api/chat", json = body,stream=True)
          # print(response.json(),response.json().get("message").get("content"))
          for line in response.iter_lines():
               if line:
                    try:
                         decoded_line = line.decode('utf-8')
                         json_chunk = json.loads(decoded_line)
                         if 'message' in json_chunk and 'content' in json_chunk['message']:
                              content = json_chunk["message"]["content"]
                              full_message+=content
                              print("Chunk:", content)
                              yield f"data: {json.dumps({'Chat GPT': content})}\n\n"
                         if json_chunk.get("done"):
                              data = json.dumps({'done': True})
                              yield f"data: {data}\n\n"
                              print(full_message)
                              print("Saving message to DB",chat_id)
                              database.save_message(json.dumps({'Chat GPT': full_message}),chat_id)
                              break

                    except json.JSONDecodeError:
                         pass
          # ai_res = {"Chat GPT": response.json().get("message").get("content")}
     database.save_message(data,chat_id)
     return Response(generate(),mimetype="text/event-stream")
          # return jsonify([ai_res,{"ChatID":chat_id}]), 200
    #  else:
    #       return jsonify({"error": "Request must be JSON"})
@app.route('/messages/savemessagenew', methods=['POST'])
def save_message_new():
    print("called save_message_new")
    if request.is_json:
        data = request.json
        chat_name = data["chatName"]
        message = json.dumps({"message":data["message"]})
        response = json.dumps({"Chat GPT":data["response"]})
        print(f"Received data: {data}")
        print(message, response)
        chatID = database.create_chat(chat_name,data["userID"])
        print(chatID)
        message_check = database.save_message(message, chatID)
        response_check = database.save_message(response, chatID)
        print(message_check, response_check)
        return jsonify({"chatID": chatID}), 200
    else:
        return jsonify({"error": "Request must be JSON"}), 400
@app.route('/messages/newchat', methods=['POST'])
def receive_new_message():
     print("recieve_message")
     print("passed here")

     message = None
     message = request.json["message"]
     full_messages = [{"role": "user", "content": message}]
     # prev_messages = json.loads(json_prev_messages)
     # print(prev_messages)
     data = json.dumps({"message":message})
     print("recieve_message")
     print(f"Received data: {data}")
     body = {
        "model": "llama3.2:1b",
        "messages": full_messages,
        "stream": True
    }
     full_message = ""
     def generate():
          nonlocal full_message
          response = requests.request("POST", "http://localhost:11434/api/chat", json = body,stream=True)
          # print(response.json(),response.json().get("message").get("content"))
          for line in response.iter_lines():
               if line:
                    try:
                         decoded_line = line.decode('utf-8')
                         json_chunk = json.loads(decoded_line)
                         if 'message' in json_chunk and 'content' in json_chunk['message']:
                              content = json_chunk["message"]["content"]
                              full_message+=content
                              print("Chunk:", content)
                              yield f"data: {json.dumps({'Chat GPT': content})}\n\n"
                         if json_chunk.get("done"):
                              data = json.dumps({'done': True, "Original Message": message, "Full Message":full_message})
                              yield f"data: {data}\n\n"
                              print(full_message)
                              # database.save_message(json.dumps({'Chat GPT': full_message}))
                              break

                    except json.JSONDecodeError:
                         pass
          # ai_res = {"Chat GPT": response.json().get("message").get("content")}
     # chat_id = database.save_message(data,chat_id)
     return Response(generate(),mimetype="text/event-stream")
          # return jsonify([ai_res,{"ChatID":chat_id}]), 200
    #  else:
    #       return jsonify({"error": "Request must be JSON"})