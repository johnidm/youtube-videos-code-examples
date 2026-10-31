from flask import Flask

app = Flask(__name__)

@app.route("/products")
def get_products():
    return [
        {"id": 1, "name": "Wireless Mechanical Keyboard"},
        {"id": 2, "name": "Retro Gamepad Keycap"},
        {"id": 3, "name": "Mechanical Linear Switch"},
    ]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3003, debug=True)