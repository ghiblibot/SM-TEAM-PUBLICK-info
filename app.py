
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SM TEAM BD</title>
    <style>
    body {
        background:#080d1c;
        color:white;
        font-family:Arial;
        text-align:center;
        padding:35px 15px;
    }
    .box {
        background:#151f35;
        padding:25px;
        border-radius:18px;
        max-width:420px;
        margin:auto;
    }
    input,button {
        width:100%;
        padding:15px;
        margin-top:15px;
        border-radius:10px;
        border:0;
        box-sizing:border-box;
    }
    button {
        background:#08c6db;
        color:#06111c;
        font-weight:bold;
    }
    </style>
    </head>
    <body>
    <div class="box">
    <h2>SM TEAM BD</h2>
    <h3>TELEGRAM PUBLIC INFO FINDER</h3>
    <p>Welcome! Please send TG Username or ID.</p>
    <form action="/search" method="get">
    <input name="user" placeholder="Enter TG Username" required>
    <button>FIND USER</button>
    </form>
    <p>Only accessible public information is shown.</p>
    </div>
    </body>
    </html>
    """

@app.route("/search")
def search():
    user = request.args.get("user", "").strip()
    return """
    <h2>SM TEAM BD</h2>
    <p>Search request received.</p>
    <p>Telegram profile lookup is not connected yet.</p>
    <p>Username/ID: """ + user + """</p>
    <a href="/">Back</a>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
