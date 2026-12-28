
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

# --------------------------------------------------
# 1. SIMULATED STUDENT DATABASE
# --------------------------------------------------

students = {
    104: {
        "id": 104,
        "name": "Alice Johnson",
        "email": "alice@example.test",
        "department": "Computer Science",
        "notes": "Interested in cybersecurity."
    },
    105: {
        "id": 105,
        "name": "Brian Smith",
        "email": "brian@example.test",
        "department": "Information Technology",
        "notes": "Interested in software engineering."
    }
}

# --------------------------------------------------
# 2. SIMULATED USERS AND AUTHENTICATION TOKENS
# --------------------------------------------------

users = {
    "alice": {
        "password": "alice123",
        "user_id": 104
    },
    "brian": {
        "password": "brian123",
        "user_id": 105
    }
}

tokens = {
    "alice-demo-token": 104,
    "brian-demo-token": 105
}


def get_authenticated_user():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header.split(" ", 1)[1]
    return tokens.get(token)


# --------------------------------------------------
# 3. HOME PAGE
# --------------------------------------------------


@app.route("/")
def home():
    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>University Student Portal</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f3f6fa;
            margin: 0;
            color: #263445;
        }
        header {
            background: #173b67;
            color: white;
            padding: 22px 8%;
        }
        main {
            max-width: 760px;
            margin: 40px auto;
            padding: 0 18px;
        }
        .card {
            background: white;
            padding: 24px;
            margin-bottom: 20px;
            border-radius: 12px;
            box-shadow: 0 3px 15px #0000000c;
        }
        input, select, button {
            box-sizing: border-box;
            padding: 11px;
            margin: 6px 0;
            border: 1px solid #ccd5df;
            border-radius: 6px;
            font-size: 14px;
        }
        input, select {
            width: 100%;
        }
        button {
            background: #1769aa;
            color: white;
            border: none;
            cursor: pointer;
        }
        pre {
            background: #f0f3f7;
            padding: 16px;
            border-radius: 8px;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }
        .status {
            font-weight: bold;
            margin-top: 12px;
        }
        .hint {
            color: #657487;
            font-size: 13px;
        }
    </style>
</head>
<body>

<header>
    <h2>University Student Portal</h2>
    <p>Student Information Dashboard</p>
</header>

<main>
    <section class="card">
        <h3>Student Login</h3>
        <p class="hint">Use one of the simulated student accounts.</p>

        <label>Username</label>
        <input id="username" value="alice">

        <label>Password</label>
        <input id="password" type="password" value="alice123">

        <button onclick="login()">Login</button>
        <p id="loginStatus" class="status">Not logged in</p>
    </section>

    <section class="card">
        <h3>Student Record Lookup</h3>

        <label>Student ID (URL parameter: userId)</label>
        <input id="studentId" type="number" value="104">

        <label>API Security Mode</label>
        <select id="mode">
            <option value="vulnerable">Vulnerable API (BOLA demo)</option>
            <option value="secure">Secured API</option>
            <option value="public-demo">Unauthenticated API demo</option>
        </select>

        <button onclick="loadStudent()">View Student Record</button>

        <p class="hint">
            Change the student ID from 104 to 105 to test access
            to another student's record.
        </p>

        <p id="resultStatus" class="status"></p>
        <pre id="result">No request made yet.</pre>
    </section>
</main>

<script>
    let accessToken = null;

    const studentInput = document.getElementById("studentId");

    // Read the student ID from the URL.
    const params = new URLSearchParams(window.location.search);
    const initialId = params.get("userId");

    if (initialId) {
        studentInput.value = initialId;
    }

    async function login() {
        const username = document.getElementById("username").value;
        const password = document.getElementById("password").value;

        try {
            const response = await fetch("/api/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({username, password})
            });

            const data = await response.json();

            if (!response.ok) {
                accessToken = null;
                document.getElementById("loginStatus").textContent =
                    "Login failed: " + data.error;
                return;
            }

            accessToken = data.token;

            document.getElementById("loginStatus").textContent =
                "Logged in successfully. User ID: " + data.user_id;

        } catch (error) {
            document.getElementById("loginStatus").textContent =
                "Login error: " + error.message;
        }
    }

    async function loadStudent() {
        const studentId = studentInput.value;
        const mode = document.getElementById("mode").value;

        if (!studentId) {
            alert("Enter a student ID.");
            return;
        }

        // Update the URL to reflect the requested student.
        const newUrl = new URL(window.location.href);
        newUrl.searchParams.set("userId", studentId);
        window.history.replaceState({}, "", newUrl);

        let endpoint = "/api/" + mode + "/students/" + studentId;

        const headers = {};

        if (mode !== "public-demo") {
            if (!accessToken) {
                document.getElementById("resultStatus").textContent =
                    "Please log in first.";
                return;
            }

            headers["Authorization"] = "Bearer " + accessToken;
        }

        try {
            const response = await fetch(endpoint, {headers});
            const data = await response.json();

            document.getElementById("resultStatus").textContent =
                "HTTP " + response.status + " " + response.statusText;

            document.getElementById("result").textContent =
                JSON.stringify(data, null, 2);

        } catch (error) {
            document.getElementById("resultStatus").textContent =
                "Request error: " + error.message;
        }
    }
</script>

</body>
</html>
    """)


# --------------------------------------------------
# 4. LOGIN ENDPOINT
# --------------------------------------------------

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    user = users.get(username)

    if not user or user["password"] != password:
        return jsonify({"error": "Invalid credentials"}), 401

    token = (
        "alice-demo-token"
        if username == "alice"
        else "brian-demo-token"
    )

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user_id": user["user_id"]
    })


# --------------------------------------------------
# 5. VULNERABLE ENDPOINT - BOLA
# --------------------------------------------------

@app.route("/api/vulnerable/students/<int:student_id>")
def vulnerable_student(student_id):

    authenticated_user = get_authenticated_user()

    if authenticated_user is None:
        return jsonify({"error": "Authentication required"}), 401

    student = students.get(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    # SECURITY FLAW:
    # We authenticate the requester but do not check
    # whether they are authorized to access this student.

    return jsonify(student)


# --------------------------------------------------
# 6. SECURE ENDPOINT - PROPER AUTHORIZATION
# --------------------------------------------------

@app.route("/api/secure/students/<int:student_id>")
def secure_student(student_id):

    authenticated_user = get_authenticated_user()

    if authenticated_user is None:
        return jsonify({"error": "Authentication required"}), 401

    student = students.get(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    # SECURITY FIX:
    # Users can only access their own student records.

    if authenticated_user != student_id:
        return jsonify({
            "error": "Forbidden",
            "message": "You are not authorized to access this record."
        }), 403

    return jsonify(student)


# --------------------------------------------------
# 7. INTENTIONALLY PUBLIC ENDPOINT
# --------------------------------------------------

@app.route("/api/public-demo/students/<int:student_id>")
def public_student(student_id):

    # SECURITY FLAW:
    # No authentication or authorization check.

    student = students.get(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student)


# --------------------------------------------------
# 8. START LOCAL DEVELOPMENT SERVER
# --------------------------------------------------

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
