from flask import Flask, request

app = Flask(__name__)

@app.route("/orders")
def get_orders():
    app.logger.info("request from API client: %s", request.headers.get("X-API-Client"))
    return [
        {"id": 1, "user_id": 1, "product_id": 1, "quantity": 2},
        {"id": 2, "user_id": 1, "product_id": 2, "quantity": 1},
        {"id": 3, "user_id": 1, "product_id": 3, "quantity": 3},
    ]

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3001, debug=True)