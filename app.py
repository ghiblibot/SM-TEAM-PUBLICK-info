
import os
import html
import base64
from io import BytesIO
from flask import Flask, request, render_template_string
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.users import GetFullUserRequest

app = Flask(__name__)

API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")
SESSION_STRING = os.environ.get("SESSION_STRING", "")

PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SM TEAM BD</title>
<style>
body {
 background:#080d1c;color:white;font-family:Arial;
 padding:25px 12px;text-align:center;
}
.box {
 background:#151f35;padding:25px;border-radius:18px;
 max-width:450px;margin:25px auto;
}
input,button {
 width:100%;padding:15px;margin-top:15px;
 border:0;border-radius:10px;box-sizing:border-box;
}
button {background:#08c6db;font-weight:bold;}
.photo {width:130px;height:130px;border-radius:50%;
 object-fit:cover;margin:15px;}
.info {background:#202d48;padding:12px;
 border-radius:9px;margin-top:10px;overflow-wrap:anywhere;}
</style>
</head>
<body>
<div class="box">
<h2>SM TEAM BD</h2>
<h3>TELEGRAM PUBLIC INFO FINDER</h3>
<form action="/search">
<input name="user" placeholder="Enter Telegram Username or ID" required>
<button>FIND USER</button>
</form>
<p>{{ message }}</p>
{% if result %}
{% if result.photo %}
<img class="photo" src="data:image/jpeg;base64,{{ result.photo }}">
{% endif %}
<div class="info">User ID: {{ result.id }}</div>
<div class="info">Username: {{ result.username }}</div>
<div class="info">First Name: {{ result.first_name }}</div>
<div class="info">Last Name: {{ result.last_name }}</div>
<div class="info">Bio: {{ result.bio }}</div>
{% endif %}
</div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE, message="Welcome! Search a Telegram username or accessible ID.", result=None)

@app.route("/search")
def search():
    query = request.args.get("user", "").strip().lstrip("@")

    if not query:
        return render_template_string(PAGE, message="Please enter a username or ID.", result=None)

    if not API_ID or not API_HASH or not SESSION_STRING:
        return render_template_string(PAGE, message="Server configuration is incomplete.", result=None)

    try:
        with TelegramClient(
            StringSession(SESSION_STRING),
            API_ID,
            API_HASH
        ) as client:

            entity = None

            if query.isdigit():
                target_id = int(query)

                # Numeric IDs are searchable only if this account
                # already has access to the corresponding user.
                for dialog in client.get_dialogs(limit=1000):
                    if dialog.id == target_id:
                        entity = dialog.entity
                        break

                if entity is None:
                    return render_template_string(
                        PAGE,
                        message="This ID is not accessible. Try a public username.",
                        result=None
                    )
            else:
                entity = client.get_entity(query)

            if not getattr(entity, "id", None):
                raise ValueError("User not found")

            full = client(GetFullUserRequest(entity))
            bio = getattr(full.full_user, "about", "") or "Not available"

            photo_data = client.download_profile_photo(entity, file=bytes)
            photo = base64.b64encode(photo_data).decode() if photo_data else None

            result = {
                "id": entity.id,
                "username": getattr(entity, "username", None) or "Not available",
                "first_name": getattr(entity, "first_name", None) or "Not available",
                "last_name": getattr(entity, "last_name", None) or "Not available",
                "bio": bio,
                "photo": photo
            }

            return render_template_string(
                PAGE,
                message="Profile found!",
                result=result
            )

    except Exception:
        return render_template_string(
            PAGE,
            message="Could not find this profile. Check the username or access.",
            result=None
        )

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
                    )
    
