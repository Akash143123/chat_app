from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI()

# In-memory storage
rooms = {}

# Frontend page
html = """

<h1>Secret Chat</h1>

<input id="room" placeholder="Secret Code">
<button onclick="joinRoom()">Join</button>

<br><br>

<input id="username" placeholder="Name">
<input id="message" placeholder="Message">

<button onclick="sendMessage()">Send</button>

<div id="chat"></div>

<script>

let currentRoom = ""

function joinRoom(){
    currentRoom = document.getElementById("room").value
}

async function sendMessage(){

    await fetch("/send",{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            room:currentRoom,
            username:document.getElementById("username").value,
            message:document.getElementById("message").value
        })
    })

    loadMessages()
}

async function loadMessages(){

    let response = await fetch("/messages/" + currentRoom)

    let data = await response.json()

    let chat = document.getElementById("chat")

    chat.innerHTML = ""

    data.messages.forEach(msg => {

        chat.innerHTML += `
            <p><b>${msg.username}</b>: ${msg.message}</p>
        `
    })
}

setInterval(loadMessages,1000)

</script>

"""

# Home page
@app.get("/", response_class=HTMLResponse)
async def home():

    return html


# Send message endpoint
@app.post("/send")
async def send_message(request: Request):

    data = await request.json()

    room = data["room"]

    # Create room if not exists
    if room not in rooms:

        rooms[room] = []

    # Store message
    rooms[room].append({
        "username": data["username"],
        "message": data["message"]
    })

    return {
        "status": "message stored"
    }


# Get messages endpoint
@app.get("/messages/{room}")
async def get_messages(room: str):

    return {
        "messages": rooms.get(room, [])
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)