from database_connector import get_connection
def add_user(name,username,password):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select * from users where username = %s",(username,))
     result = mycursor.fetchall()
     if len(result)>=1:
          mydb.close()
          return "Username already exists"
     mycursor.execute("insert into users (name,username,password) values (%s,%s,%s)", (name,username,password))
     user_id=mycursor.lastrowid
     mydb.commit()
     mydb.close()
     return user_id
def getChatsByUserID(user_id):
    mydb = get_connection()
    mycursor = mydb.cursor()
    mycursor.execute("select chat_name, id from chats where user_id = %s",(user_id,))
    result = mycursor.fetchall()
    print("getChatsByUserID result:",result,user_id)
    mydb.close()
    return result
def check_login(username,password):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select * from users where username = %s and password = %s",(username,password))
     result = mycursor.fetchall()
     mydb.close()
     return result
def create_chat(chat_name,user_id):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("insert into chats (chat_name,user_id) values (%s,%s)", (chat_name,user_id))
     chat_id = mycursor.lastrowid
     mydb.commit() 
     mydb.close()
     return chat_id
def save_message(message,chat_id):
     mydb = get_connection()
     mycursor = mydb.cursor()
     if chat_id:
          print("dbSaveMessage",message,chat_id)
          mycursor.execute("update chats set messages = JSON_ARRAY_APPEND(messages,'$', %s) where id = %s", (message,chat_id))
          mydb.commit() 
          mydb.close()
          return ["Message saved successfully",message]
     else:
        return "Chat ID is required"
    #  return chat_id
def selectall():
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select messages from chats limit 1")
     result = mycursor.fetchall()
     mydb.close()
     return result
def get_user_id(name,username):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select * from users where name = %s and username = %s",(name,username))
     result = mycursor.fetchall()
     mydb.close()
     return result
def getMessages(chatID):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select messages from chats where id = %s", (chatID,))
     result = mycursor.fetchall()
     mydb.close()
     return result
def getHistory(chatID):
     mydb = get_connection()
     mycursor = mydb.cursor()
     mycursor.execute("select messages from chats where id = %s", (chatID,))
     result = mycursor.fetchall()
     mydb.close()
     return result[0][0]