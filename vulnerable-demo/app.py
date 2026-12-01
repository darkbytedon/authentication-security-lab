from flask import Flask, request, jsonify, session

app = Flask(__name__)

# INTENTIONAL SECURITY WEAKNESS:
# Hardcoded and predictable development secret.
app.config["SECRET_KEY"] = "insecure-training-secret"

# INTENTIONAL SECURITY WEAKNESS:
# Passwords are stored in plaintext.
users = {
    "alice": {
        "username": "alice",
        "password": "alice123"
    },
    "bob": {
        "username": "bob",
        "password": "bob123"
    }
}


@app.post("/api/login")
def login():

    # INTENTIONAL SECURITY WEAKNESS:
    # No login rate limiting.

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "Username and password required"}), 400

    user = users.get(username)

    # INTENTIONAL SECURITY WEAKNESS:
    # Different responses enable username enumeration.
    if user is None:
        return jsonify({"error": "Username not found"}), 401

    if password != user["password"]:
        return jsonify({"error": "Incorrect password"}), 401

    session["username"] = username

    return jsonify({"message": "Login successful"}), 200


@app.get("/api/profile")
def profile():

    username = session.get("username")

    if username is None:
        return jsonify({"error": "Authentication required"}), 401

    return jsonify({"username": username}), 200


@app.post("/api/logout")
def logout():

    session.clear()

    return jsonify({"message": "Logged out"}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)
