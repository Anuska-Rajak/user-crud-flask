import json
import os
import re
from flask import Flask, jsonify, request

app = Flask(__name__)
DATA_FILE = "data.json"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_str(value):
    return "" if value is None else str(value).strip()


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = json.load(f)
            return content if isinstance(content, list) else []
    except json.JSONDecodeError:
        return []


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def find_user_index(users, identifier):
    target = clean_str(identifier).lower()
    for i, user in enumerate(users):
        if clean_str(user.get("email")).lower() == target:
            return i
        if user.get("id") is not None and clean_str(user.get("id")).lower() == target:
            return i
    return -1


@app.route("/users", methods=["POST"])
def create_user():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    required_fields = ["name", "gender", "mob", "dob"]
    missing = [f for f in required_fields if not clean_str(body.get(f))]

    email = clean_str(body.get("email")).lower()
    user_id = clean_str(body.get("id"))

    if not email and not user_id:
        missing.append("email or id")

    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    if email and not EMAIL_PATTERN.match(email):
        return jsonify({"error": "Invalid email format"}), 400

    users = load_data()

    if email and find_user_index(users, email) != -1:
        return jsonify({"error": "Record with this email already exists"}), 409
    if user_id and find_user_index(users, user_id) != -1:
        return jsonify({"error": "Record with this id already exists"}), 409

    record = {
        "name": clean_str(body["name"]),
        "gender": clean_str(body["gender"]),
        "mob": clean_str(body["mob"]),
        "dob": clean_str(body["dob"]),
    }
    if email:
        record["email"] = email
    if user_id:
        record["id"] = user_id

    users.append(record)
    save_data(users)
    return jsonify({"message": "User created", "data": record}), 201


@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(load_data()), 200


@app.route("/users/<identifier>", methods=["PUT"])
def update_user(identifier):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    users = load_data()
    idx = find_user_index(users, identifier)
    if idx == -1:
        return jsonify({"error": "User not found"}), 404

    updatable_fields = ["name", "gender", "mob", "dob"]
    updated = False
    for field in updatable_fields:
        if field in body:
            value = clean_str(body[field])
            if not value:
                return jsonify({"error": f"Field '{field}' cannot be empty"}), 400
            users[idx][field] = value
            updated = True

    if not updated:
        return jsonify({"error": "Provide at least one field to update: name, gender, mob, dob"}), 400

    save_data(users)
    return jsonify({"message": "User updated", "data": users[idx]}), 200


@app.route("/users/<identifier>", methods=["DELETE"])
def delete_user(identifier):
    users = load_data()
    idx = find_user_index(users, identifier)
    if idx == -1:
        return jsonify({"error": "User not found"}), 404

    deleted = users.pop(idx)
    save_data(users)
    return jsonify({"message": "User deleted", "data": deleted}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)