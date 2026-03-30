from flask import Flask, request, jsonify
from database import init_db, get_db

app = Flask(__name__)

# Route 1: Add a subject
@app.route("/subjects", methods=["POST"])
def add_subject():
    data = request.get_json()        # reads the JSON body sent by the client
    name = data.get("name")          # pulls out the "name" field

    if not name:
        return jsonify({"error": "Subject name is required"}), 400

    conn = get_db()
    try:
        conn.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
        conn.commit()
        return jsonify({"message": f"Subject '{name}' added!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()                 # always close the connection when done

# Route 2: Mark attendance
@app.route("/attendance", methods=["POST"])
def mark_attendance():
    data = request.get_json()
    subject_name = data.get("subject")
    date = data.get("date")          # format: "2024-01-15"
    status = data.get("status")      # "present" or "absent"

    if not all([subject_name, date, status]):
        return jsonify({"error": "subject, date, and status are all required"}), 400

    conn = get_db()
    try:
        subject = conn.execute(
            "SELECT id FROM subjects WHERE name = ?", (subject_name,)
        ).fetchone()                 # fetchone() returns one row, or None

        if not subject:
            return jsonify({"error": "Subject not found"}), 404

        conn.execute(
            "INSERT INTO attendance (subject_id, date, status) VALUES (?, ?, ?)",
            (subject["id"], date, status)
        )
        conn.commit()
        return jsonify({"message": "Attendance marked!"}), 201
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)