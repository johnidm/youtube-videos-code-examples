from flask import Flask

app = Flask(__name__)

@app.route("/users")
def get_users():
    return [
        {"id": 1, "name": "John Doe", "email": "john.doe@example.com"},
        {"id": 2, "name": "Jane Smith", "email": "jane.smith@example.com"},
        {"id": 3, "name": "Alice Johnson", "email": "alice.johnson@example.com"},
    ]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3002, debug=True)