// User pings server with question, with the chat name request and bot response happening asynchronously
// Server returns with chat name and stream of text for the response, which is displayed on browser, also returns chatID that is stored
const navigationEntries = performance.getEntriesByType("navigation");
if (navigationEntries.length > 0 && navigationEntries[0].type === "reload") {
    window.location.href = "http://127.0.0.1:5000/"; 
}

let chatIDs = {}
if(sessionStorage.getItem("chatIDs")){
    chatIDs = JSON.parse(sessionStorage.getItem("chatIDs"))
    console.log("Loaded chatIDs from sessionStorage:", chatIDs)
    if(window.location.href.endsWith("/chat")){
        const chat_title=document.getElementById("chatList")
        for (const name in chatIDs){
            const btn = document.createElement("button")
            btn.innerHTML=name
            btn.onclick=function(){
                console.log("clicked",btn.innerHTML);
                gotoChat(btn.innerHTML)
                }
            chat_title.appendChild(btn)
        }
    }
}
let userID = null
try {
    userID = sessionStorage.getItem("userID")
} catch (error) {
    userID = null
}
let isNew = false
let currentChatID = null

function newChat(){
     isNew = true
     document.getElementById("chatHistory").innerHTML = "<h2>Messages</h2>";
     currentChatID = null
     document.getElementById('currentChat').style.display = "flex"
    //  document.getElementById('currentChat').innerHTML = ""
}
if(document.getElementById('signup_button')){
     document.getElementById('signup_button').addEventListener('click', function(e) {
          e.preventDefault()
          const name = document.getElementById("name").value;
          const username = document.getElementById("username").value;
          const password = document.getElementById("password").value;
          fetch('/users/signup', {
               method: 'POST',
               headers: {
                    'Content-Type': 'application/json',
               },
               body: JSON.stringify({ name: name, username: username, password: password}),
          })
          .then(response => response.json())
          .then(data => {
                if(data.message=="Username already exists"){
                    alert("Username already exists, please choose a different username")
                    return
                }
               console.log(data);
               sessionStorage.setItem("userID", data[1]["userID"]);
               sessionStorage.removeItem("chatIDs");
               window.location.href = "chat"
          })
          .catch(error => console.error('Error:', error));
          console.log("a")
     })
}
else if(document.getElementById('login_button')){
     document.getElementById('login_button').addEventListener('click', function(e) {
          e.preventDefault()
          const username = document.getElementById("username").value;
          const password = document.getElementById("password").value;
          fetch('/users/login', {
               method: 'POST',
               headers: {
                    'Content-Type': 'application/json',
               },
               body: JSON.stringify({ username: username, password: password}),
          })
          .then(response => response.json())
          .then(data => {console.log(data,data[0]);
               if(data[0].message=="Correct Login"){
                    sessionStorage.setItem("userID", data[1]["userID"]);
                    console.log("userChats:",data[1]["userChats"])
                    sessionStorage.setItem("chatIDs", JSON.stringify(data[1]["userChats"]));
                    window.location.href = "chat"
               }
               else{
                    alert("Username/password is incorrect")
               }
          }
     
     )
          .catch(error => console.error('Error:', error));
          console.log("a")
     })
}
else if(document.getElementById('input')){
     document.getElementById('input').addEventListener('keydown', function(event) {
          if (event.key === "Enter") {
            event.preventDefault();
            submitMessage()
        }

     })
};
function showMessage(data){
     message_table = document.getElementById("chatHistory")
     message = document.createElement("p")
     for(const element in data){
          if(element=="message"){element_usable="User"}
          else{element_usable=element}
          console.log(element,data[element])
          message.innerHTML = "<pre>"+"<code>"+marked.parse(element_usable+": "+data[element])+"</code>"+"</pre>"
          if(element=="Chat GPT"){
            message.style.justifyContent = "left"
            message.style.textAlign = "left"
          }
          else{
            message.style.justifyContent = "right"
            message.style.textAlign = "right"
          }
     }
     // br = document.createElement("br")
     // message_table.appendChild(br)
     message_table.appendChild(message)
}
async function gotoChat(name){
    console.log("going to chat:", name)
    const chatID = chatIDs[name]
    document.getElementById('currentChat').style.display = "flex"
    if(chatID==currentChatID){
        return
    }
    try {
        const history = await fetch('/messages/gethistory', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chatID: chatID }),
        });
        const data = await history.json();
        console.log("Chat history data:", data);
        parsed_data = JSON.parse(data);
        console.log("Parsed chat history:", parsed_data);
        currentChatID = chatID
        final_messages = parsed_data.map(message => JSON.parse(message));
        document.getElementById("chatHistory").innerHTML = "<h2>Messages</h2>";
        for (const msg of final_messages) {
            showMessage(msg);
        }
        // const message_table = document.getElementById("chatHistory");
        // message_table.innerHTML = "";
    } catch (error) {
        console.error("Error fetching chat history:", error);
    }}
function disableAllButtons() {
    const buttons = document.querySelectorAll('button, input[type="button"], input[type="submit"]');

    buttons.forEach(button => {
        button.disabled = true;
    });
}

function enableAllButtons() {
    const buttons = document.querySelectorAll('button, input[type="button"], input[type="submit"]');
    buttons.forEach(button => {
        button.disabled = false;
    });
}
async function submitMessage(){
     input = document.getElementById("input").value
     document.getElementById("input").value = ""
     showMessage({User:input})
    // console.log(chatName)
    disableAllButtons()
    if(isNew){
        const message = fetch('/messages/newchat', {
               method: 'POST',
               headers: {
                    'Content-Type': 'application/json',
               },
               body: JSON.stringify({ message:input}),
          })
          .then(async response => {
               console.log("starting stream");

               const reader = response.body.getReader();
               const decoder = new TextDecoder('utf-8');
               const message_table = document.getElementById("chatHistory");
               const message = document.createElement("p");
               message_table.appendChild(message);
               message.innerHTML = "Chat GPT: "
               message.style.justifyContent = "left"
               message.style.textAlign = "left"

               while (true) {
                  const { done, value } = await reader.read();
                  if (done){
                    marked_output=marked.parse(message.innerHTML)
                    console.log(marked_output)
                    message.innerHTML="<pre>"+"<code>"+marked_output+"</code>"+"</pre>"
                    break
                  }

                  const chunk = decoder.decode(value);
                  console.log(chunk)
                  const lines = chunk.split("\n\n").filter(line => line.startsWith("data: "));
                  for (const line of lines) {
                     const jsonStr = line.substring(6);
                     try {
                           const data = JSON.parse(jsonStr);


                           if (data["Chat GPT"]) {
                              message.innerHTML += data["Chat GPT"];
                              message_table.scrollTop = message_table.scrollHeight;
                           }


                         //   if (data.ChatID !== undefined) {
                         //      chatID = data.ChatID;
                         //   }

                           if (data.done) {
                              console.log("stream finished");
                              full_message = data["Full Message"];
                              original_message = data["Original Message"];
                              break;
                           }

                     } catch (e) {
                           console.error("JSON parse error", e);
                     }
                  }
               }

            })
		const name = fetch('/messages/chatname', {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({ message:input}),
			})
			.then(response => response.json())
			.then(data => {console.log(data)
				console.log(data)
				// chatID = data["ChatID"]
                try {
                    console.log("Parsing chat name:", data["ChatName"])
                    try{chatName = JSON.parse(data["ChatName"])} catch {chatName = data["ChatName"]}
                    console.log("Parsed chat name:", chatName)
                    const chat_title=document.getElementById("chatList")
                    console.log("chat_title element:", chat_title)
                    const btn = document.createElement("button")
                    console.log("Created button element:", btn)
                    console.log("chatName:", chatName)
                    btn.innerHTML=chatName
                    console.log("Set button innerHTML:", btn.innerHTML)
                    btn.disabled = true
                    console.log("Disabled button:", btn)
                    console.log("Created button:", btn)
                    btn.onclick=function(){
                        console.log("clicked",btn.innerHTML);
                        gotoChat(btn.innerHTML)
                        }
                    chat_title.appendChild(btn)
                    console.log(btn, chat_title)
                } catch (error) {
                    chatName = data["ChatName"]
                }
                // chatIDs[chatName]=chatID
                original_message = data["Original Message"];
			}
		
		) .catch(error => console.error('Error:', error));
        Promise.all([name,message]).then(() => {
            console.log("Both name and message fetched", chatName,full_message);
            fetch('/messages/savemessagenew', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message:original_message, chatName:chatName, response: full_message,userID:userID}),
            })
            .then(response => response.json())
			.then(data => {console.log(data)
                chatIDs[chatName]=data["chatID"]
                console.log(chatIDs)
                currentChatID = data["chatID"]
                enableAllButtons()
				// console.log(data,JSON.parse(data["ChatName"]))
				// const chat_title=document.getElementById("chatList")
				// const p = document.createElement("p")
				// // chatID = data["ChatID"]
                // chatName = JSON.parse(data["ChatName"])
                // // chatIDs[chatName]=chatID
				// p.innerHTML=JSON.parse(data["ChatName"])
				// chat_title.appendChild(p)
                // console.log("chatID:", chatID);
                // original_message = data["Original Message"];
			}
		
		) .catch(error => console.error('Error:', error));
            isNew = false
        })
	}
    else{
        const chatID = chatIDs[chatName]
        console.log("Existing chatID:", chatID);
        const message = fetch('/messages/message', {
               method: 'POST',
               headers: {
                    'Content-Type': 'application/json',
               },
               body: JSON.stringify({ message:input, chatID:chatID}),
          })
          .then(async response => {
               console.log("starting stream");

               const reader = response.body.getReader();
               const decoder = new TextDecoder('utf-8');
               const message_table = document.getElementById("chatHistory");
               const message = document.createElement("p");
               message_table.appendChild(message);
               message.innerHTML = "Chat GPT: "
               message.style.justifyContent = "left"
               message.style.textAlign = "left"

               while (true) {
                  const { done, value } = await reader.read();
                  if (done){
                    marked_output=marked.parse(message.innerHTML)
                    console.log(marked_output)
                    message.innerHTML="<pre>"+"<code>"+marked_output+"</code>"+"</pre>"
                    break
                  }

                  const chunk = decoder.decode(value);
                  console.log(chunk)
                  const lines = chunk.split("\n\n").filter(line => line.startsWith("data: "));
                  for (const line of lines) {
                     const jsonStr = line.substring(6);
                     try {
                           const data = JSON.parse(jsonStr);


                           if (data["Chat GPT"]) {
                              message.innerHTML += data["Chat GPT"];
                              message_table.scrollTop = message_table.scrollHeight;
                           }


                         //   if (data.ChatID !== undefined) {
                         //      chatID = data.ChatID;
                         //   }

                           if (data.done) {
                              console.log("stream finished");
                              full_message = data["Full Message"];
                              original_message = data["Original Message"];
                              enableAllButtons()
                              break;
                           }

                     } catch (e) {
                           console.error("JSON parse error", e);
                     }
                  }
               }

            })
    }
     console.log(input)
}