import os

import requests
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:5000")

PAGE = """
<!doctype html>
<title>Patient records</title>
<h1>Patient records</h1>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
<form method="post" action="/add">
  <input name="name" placeholder="Name" required>
  <input name="age" type="number" min="0" max="130" placeholder="Age" required>
  <input name="ailment" placeholder="Ailment" required>
  <button>Add</button>
</form>
<table border="1" cellpadding="6">
  <tr><th>ID</th><th>Name</th><th>Age</th><th>Ailment</th></tr>
  {% for p in patients %}
  <tr><td>{{ p.id }}</td><td>{{ p.name }}</td><td>{{ p.age }}</td><td>{{ p.ailment }}</td></tr>
  {% endfor %}
</table>
"""


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/")
def index():
    patients, error = [], None
    try:
        response = requests.get(f"{BACKEND_URL}/api/patients", timeout=3)
        response.raise_for_status()
        patients = response.json()
    except requests.RequestException:
        error = "Backend is not reachable"
    return render_template_string(PAGE, patients=patients, error=error)


@app.post("/add")
def add():
    try:
        requests.post(
            f"{BACKEND_URL}/api/patients", json=request.form.to_dict(), timeout=3
        ).raise_for_status()
    except requests.RequestException:
        return "Could not save the patient", 502
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
