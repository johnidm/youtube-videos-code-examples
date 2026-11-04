from flask import Flask, request
 
app = Flask(__name__)
 
# Known API clients: key -> client name
API_CLIENTS = {
    "secret-key-1": "mobile-app",
    "secret-key-2": "web-app",
}
 
@app.route("/verify")
def verify():
    client = API_CLIENTS.get(request.headers.get("X-API-Key", ""))
    if client is None:
        return {"error": "missing or invalid API key"}, 401
    return "", 200, {"X-API-Client": client}
 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3004, debug=True)