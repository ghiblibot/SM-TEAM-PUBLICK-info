
import os
import html
from flask import Flask, request, render_template_string
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.users import GetFullUserRequest

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SM TEAM BD</title>
<style>
body{background:#080d1c;color:white;font-family:Arial;text-align:center;padding:25px 12px}
.box{background:#151f35;padding:25px;border-radius:18px;max-width:430px;margin:25px auto}
input,button{width:100%;padding:15px;margin-top:15px;border:0;border-radius:10px;box-sizing:border-box}
button{background:#08c6db;font-weight:bold}
.info{background:#202d48;padding:12px;margin-top:10px;border-radius:9px;overflow-wrap:anywhere}
img{width:120px;height:120px;border-radius:50%;object-fit:cover}
</style>
</head>
<body><div class="box">
<h2>SM TEAM BD</h2>
<h3>TELEGRAM PUBLIC INFO FINDER</h3>
<form action="/search">
<input name="user" placeholder="Telegram Username or ID" required>
<button>FIND USER</button>
</form>
<p>{{message}}</p>
{% if result %}
{% if result.photo %}<img src="data:image/jpeg;base64,{{result.photo}}">{% endif %}
{% for key,value in result.items() %}
{% if key != 'photo' %}<div class="info"><b>{{key}}:</b> {{value}}</div>{% endif %}
{% endfor %}
{% endif %}
</div></body></html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE, message="Welcome! Search a Telegram username.", result=None)

@app.route("/search")
def search():
    query = request.args.get("user", "").strip().lstrip("@")

    api_id = os.getenv("API_ID", "")
    api_hash = os.getenv("API_HASH", "")
    session = os.getenv("SESSION_STRING", "")

    if not query:
        message = "Please enter a username or ID."
        return render_template_string(PAGE, message=message, result=None)

    if not api_id or not api_hash or not session:
        return render_template_string(PAGE, message="Server configuration incomplete.", result=None)

    try:
        with TelegramClient(StringSession(session), int(api_id), api_hash) as client:
            if query.isdigit():
                target = int(query)
                entity = None
                for dialog in client.get_dialogs(limit=1000):
                    if dialog.id == target:
                        entity = dialog.entity
                        break
                if entity is None:
                    raise ValueError("ID not accessible")
            else:
                entity = client.get_entity(query)

            if not getattr(entity, "id", None):
                raise ValueError("User not found")

            full = client(GetFullUserRequest(entity))
            photo_bytes = client.download_profile_photo(entity, file=bytes)

            import base64
            result = {
                "User ID": entity.id,
                "Username": getattr(entity, "username", None) or "Not available",
                "First Name": getattr(entity, "first_name", None) or "Not available",
                "Last Name": getattr(entity, "last_name", None) or "Not available",
                "Bio": getattr(full.full_user, "about", "") or "Not available",
                "photo": base64.b64encode(photo_bytes).decode() if photo_bytes else None
            }

        return render_template_string(PAGE, message="Profile found!", result=result)

    except Exception:
        return render_template_string(PAGE, message="User not found or not accessible.", result=None)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
