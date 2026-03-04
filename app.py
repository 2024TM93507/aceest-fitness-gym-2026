"""
Aceest Fitness & Gym - Flask Web Application
A fitness and gym management system built with Flask.
Provides endpoints for program management, client management,
calorie estimation, BMI calculation, and progress tracking.
"""

from flask import Flask, request, jsonify, render_template
from flasgger import swag_from
from swagger_docs import init_swagger

app = Flask(__name__)

# Initialize Swagger documentation
swagger = init_swagger(app)

# ---------------------------------------------------------------------------
# Data Store: Fitness Programs
# ---------------------------------------------------------------------------
PROGRAMS = {
    "Fat Loss (FL)": {
        "workout": (
            "Mon: Back Squat 5x5 + Core\n"
            "Tue: EMOM 20min Assault Bike\n"
            "Wed: Bench Press + 21-15-9\n"
            "Thu: Deadlift + Box Jumps\n"
            "Fri: Zone 2 Cardio 30min"
        ),
        "diet": (
            "Breakfast: Egg Whites + Oats\n"
            "Lunch: Grilled Chicken + Brown Rice\n"
            "Dinner: Fish Curry + Millet Roti\n"
            "Target: ~2000 kcal"
        ),
        "calorie_factor": 22,
    },
    "Muscle Gain (MG)": {
        "workout": (
            "Mon: Squat 5x5\n"
            "Tue: Bench 5x5\n"
            "Wed: Deadlift 4x6\n"
            "Thu: Front Squat 4x8\n"
            "Fri: Incline Press 4x10\n"
            "Sat: Barbell Rows 4x10"
        ),
        "diet": (
            "Breakfast: Eggs + Peanut Butter Oats\n"
            "Lunch: Chicken Biryani\n"
            "Dinner: Mutton Curry + Rice\n"
            "Target: ~3200 kcal"
        ),
        "calorie_factor": 35,
    },
    "Beginner (BG)": {
        "workout": (
            "Full Body Circuit:\n"
            "- Air Squats\n"
            "- Ring Rows\n"
            "- Push-ups\n"
            "Focus: Technique & Consistency"
        ),
        "diet": (
            "Balanced Tamil Meals\n"
            "Idli / Dosa / Rice + Dal\n"
            "Protein Target: 120g/day"
        ),
        "calorie_factor": 26,
    },
}

# In-memory client and progress storage
clients_db = {}
progress_db = {}


# ---------------------------------------------------------------------------
# Helper / Business-Logic Functions
# ---------------------------------------------------------------------------

def calculate_calories(weight, program_name):
    """Return estimated daily calories based on weight and program."""
    program = PROGRAMS.get(program_name)
    if program is None:
        return None
    if weight is None or weight <= 0:
        return None
    return int(weight * program["calorie_factor"])


def calculate_bmi(weight, height_cm):
    """Return BMI value and category given weight (kg) and height (cm)."""
    if weight is None or height_cm is None:
        return None, None
    if weight <= 0 or height_cm <= 0:
        return None, None

    height_m = height_cm / 100.0
    bmi = round(weight / (height_m * height_m), 1)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return bmi, category


def get_program(name):
    """Return a program dict by name, or None."""
    return PROGRAMS.get(name)


def list_programs():
    """Return list of all program names."""
    return list(PROGRAMS.keys())


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    """Home page showing gym overview."""
    return render_template("index.html", programs=PROGRAMS)


@app.route("/programs", methods=["GET"])
@swag_from('swagger_docs/programs.yml')
def programs():
    """Return all fitness programs."""
    return jsonify({"programs": list_programs()})


@app.route("/programs/<program_name>", methods=["GET"])
def program_detail(program_name):
    """Return details of a specific program."""
    prog = get_program(program_name)
    if prog is None:
        return jsonify({"error": "Program not found"}), 404
    return jsonify({"name": program_name, **prog})


@app.route("/calories", methods=["GET"])
@swag_from('swagger_docs/calories.yml')
def calories():
    """Calculate estimated daily calories.
    Query params: weight (float), program (str)
    """
    try:
        weight = float(request.args.get("weight", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid weight value"}), 400

    program_name = request.args.get("program", "")
    result = calculate_calories(weight, program_name)

    if result is None:
        return jsonify({"error": "Invalid weight or program name"}), 400

    return jsonify({"weight": weight, "program": program_name, "calories": result})


@app.route("/bmi", methods=["GET"])
def bmi():
    """Calculate BMI.
    Query params: weight (float), height (float, in cm)
    """
    try:
        weight = float(request.args.get("weight", 0))
        height = float(request.args.get("height", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid weight or height value"}), 400

    bmi_val, category = calculate_bmi(weight, height)

    if bmi_val is None:
        return jsonify({"error": "Weight and height must be positive numbers"}), 400

    return jsonify({
        "weight": weight,
        "height": height,
        "bmi": bmi_val,
        "category": category,
    })


@app.route("/clients", methods=["GET"])
def get_clients():
    """List all registered clients."""
    return jsonify({"clients": list(clients_db.values())})


@app.route("/clients", methods=["POST"])
def add_client():
    """Register a new client.
    JSON body: { name, age, weight, height, program }
    """
    data = request.get_json(silent=True)
    if not data or not data.get("name"):
        return jsonify({"error": "Client name is required"}), 400

    name = data["name"].strip()
    if not name:
        return jsonify({"error": "Client name is required"}), 400

    program_name = data.get("program", "")
    weight = data.get("weight", 0)

    cal = calculate_calories(weight, program_name) if weight and program_name else None

    client = {
        "name": name,
        "age": data.get("age"),
        "weight": weight,
        "height": data.get("height"),
        "program": program_name,
        "calories": cal,
    }
    clients_db[name] = client
    progress_db.setdefault(name, [])

    return jsonify({"message": f"Client '{name}' saved", "client": client}), 201


@app.route("/clients/<client_name>", methods=["GET"])
def get_client(client_name):
    """Get a specific client's profile."""
    client = clients_db.get(client_name)
    if client is None:
        return jsonify({"error": "Client not found"}), 404
    return jsonify({"client": client})


@app.route("/clients/<client_name>/progress", methods=["GET"])
def get_progress(client_name):
    """Get a client's weekly progress history."""
    if client_name not in clients_db:
        return jsonify({"error": "Client not found"}), 404
    records = progress_db.get(client_name, [])
    return jsonify({"client": client_name, "progress": records})


@app.route("/clients/<client_name>/progress", methods=["POST"])
def add_progress(client_name):
    """Log weekly adherence for a client.
    JSON body: { week, adherence }
    """
    if client_name not in clients_db:
        return jsonify({"error": "Client not found"}), 404

    data = request.get_json(silent=True)
    if not data or "week" not in data or "adherence" not in data:
        return jsonify({"error": "week and adherence are required"}), 400

    try:
        adherence = int(data["adherence"])
    except (TypeError, ValueError):
        return jsonify({"error": "adherence must be an integer"}), 400

    record = {"week": data["week"], "adherence": adherence}
    progress_db[client_name].append(record)

    return jsonify({"message": "Progress logged", "record": record}), 201


@app.route("/health", methods=["GET"])
@swag_from('swagger_docs/health.yml')
def health():
    """Health-check endpoint for CI/CD pipelines."""
    return jsonify({"status": "healthy"})


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
