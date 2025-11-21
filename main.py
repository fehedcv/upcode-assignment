from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

DATA_FILE = "products.json"


def load_products():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_products(products):
    with open(DATA_FILE, "w") as f:
        json.dump(products, f, indent=2)


@app.route("/api/products", methods=["GET"])
def get_products():
    products = load_products()
    return jsonify(products)


@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    products = load_products()
    for p in products:
        if p.get("id") == product_id:
            return jsonify(p)
    return jsonify({"error": "product not found"}), 404


@app.route("/api/products", methods=["POST"])
def create_product():
    products = load_products()
    data = request.get_json()

    if not data or "name" not in data or "price" not in data:
        return jsonify({"error": "name and price required"}), 400

    if products:
        new_id = max(p.get("id", 0) for p in products) + 1
    else:
        new_id = 1

    product = {
        "id": new_id,
        "name": data.get("name"),
        "price": data.get("price"),
        "description": data.get("description", "")
    }

    products.append(product)
    save_products(products)
    return jsonify(product), 201


@app.route("/api/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    products = load_products()
    data = request.get_json()

    for p in products:
        if p.get("id") == product_id:
            if "name" in data:
                p["name"] = data["name"]
            if "price" in data:
                p["price"] = data["price"]
            if "description" in data:
                p["description"] = data["description"]
            save_products(products)
            return jsonify(p)

    return jsonify({"error": "product not found"}), 404


@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    products = load_products()
    new_products = [p for p in products if p.get("id") != product_id]

    if len(new_products) == len(products):
        return jsonify({"error": "product not found"}), 404

    save_products(new_products)
    return jsonify({"message": "product deleted"})


app.run()