import json
from database import getMessages
result = getMessages(6)
print(result[0][0])
final = json.loads(result[0][0])
print(result,final)