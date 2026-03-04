"""
Comprehensive Pytest suite for the ACEest Fitness & Gym Flask application.
Tests cover: helper functions, all API endpoints, edge cases, and error handling.
"""

import pytest
from app import app, calculate_calories, calculate_bmi, get_program, list_programs


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def client():
    """Create a Flask test client for each test."""
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


@pytest.fixture(autouse=True)
def reset_state():
    """Reset in-memory databases before each test."""
    from app import clients_db, progress_db
    clients_db.clear()
    progress_db.clear()


# ---------------------------------------------------------------------------
# Unit Tests: Business Logic Functions
# ---------------------------------------------------------------------------

class TestCalculateCalories:
    def test_fat_loss_program(self):
        result = calculate_calories(70, "Fat Loss (FL)")
        assert result == 70 * 22

    def test_muscle_gain_program(self):
        result = calculate_calories(80, "Muscle Gain (MG)")
        assert result == 80 * 35

    def test_beginner_program(self):
        result = calculate_calories(65, "Beginner (BG)")
        assert result == 65 * 26

    def test_invalid_program_returns_none(self):
        result = calculate_calories(70, "Nonexistent Program")
        assert result is None

    def test_zero_weight_returns_none(self):
        result = calculate_calories(0, "Fat Loss (FL)")
        assert result is None

    def test_negative_weight_returns_none(self):
        result = calculate_calories(-50, "Fat Loss (FL)")
        assert result is None

    def test_none_weight_returns_none(self):
        result = calculate_calories(None, "Fat Loss (FL)")
        assert result is None

    def test_returns_integer(self):
        result = calculate_calories(73.5, "Fat Loss (FL)")
        assert isinstance(result, int)


class TestCalculateBMI:
    def test_normal_bmi(self):
        bmi, category = calculate_bmi(70, 175)
        assert bmi == 22.9
        assert category == "Normal"

    def test_underweight_bmi(self):
        bmi, category = calculate_bmi(45, 170)
        assert bmi < 18.5
        assert category == "Underweight"

    def test_overweight_bmi(self):
        bmi, category = calculate_bmi(85, 170)
        assert 25 <= bmi < 30
        assert category == "Overweight"

    def test_obese_bmi(self):
        bmi, category = calculate_bmi(120, 170)
        assert bmi >= 30
        assert category == "Obese"

    def test_zero_height_returns_none(self):
        bmi, category = calculate_bmi(70, 0)
        assert bmi is None
        assert category is None

    def test_zero_weight_returns_none(self):
        bmi, category = calculate_bmi(0, 175)
        assert bmi is None
        assert category is None

    def test_negative_values_return_none(self):
        bmi, category = calculate_bmi(-70, 175)
        assert bmi is None

    def test_none_values_return_none(self):
        bmi, category = calculate_bmi(None, None)
        assert bmi is None
        assert category is None


class TestProgramHelpers:
    def test_list_programs_returns_all_three(self):
        programs = list_programs()
        assert len(programs) == 3
        assert "Fat Loss (FL)" in programs
        assert "Muscle Gain (MG)" in programs
        assert "Beginner (BG)" in programs

    def test_get_program_existing(self):
        prog = get_program("Fat Loss (FL)")
        assert prog is not None
        assert "calorie_factor" in prog
        assert prog["calorie_factor"] == 22

    def test_get_program_nonexistent(self):
        prog = get_program("Unknown")
        assert prog is None


# ---------------------------------------------------------------------------
# Integration Tests: API Endpoints
# ---------------------------------------------------------------------------

class TestHomeEndpoint:
    def test_home_returns_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200

    def test_home_contains_title(self, client):
        resp = client.get("/")
        assert b"ACEest" in resp.data


class TestHealthEndpoint:
    def test_health_returns_healthy(self, client):
        resp = client.get("/health")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["status"] == "healthy"


class TestProgramsEndpoint:
    def test_list_programs(self, client):
        resp = client.get("/programs")
        data = resp.get_json()
        assert resp.status_code == 200
        assert len(data["programs"]) == 3

    def test_program_detail_found(self, client):
        resp = client.get("/programs/Fat Loss (FL)")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["name"] == "Fat Loss (FL)"
        assert "workout" in data
        assert "diet" in data

    def test_program_detail_not_found(self, client):
        resp = client.get("/programs/InvalidProgram")
        assert resp.status_code == 404


class TestCaloriesEndpoint:
    def test_valid_calorie_request(self, client):
        resp = client.get("/calories?weight=70&program=Fat Loss (FL)")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["calories"] == 1540

    def test_invalid_weight(self, client):
        resp = client.get("/calories?weight=abc&program=Fat Loss (FL)")
        assert resp.status_code == 400

    def test_invalid_program(self, client):
        resp = client.get("/calories?weight=70&program=InvalidProgram")
        assert resp.status_code == 400

    def test_zero_weight(self, client):
        resp = client.get("/calories?weight=0&program=Fat Loss (FL)")
        assert resp.status_code == 400


class TestBMIEndpoint:
    def test_valid_bmi_request(self, client):
        resp = client.get("/bmi?weight=70&height=175")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["bmi"] == 22.9
        assert data["category"] == "Normal"

    def test_invalid_weight(self, client):
        resp = client.get("/bmi?weight=abc&height=175")
        assert resp.status_code == 400

    def test_zero_height(self, client):
        resp = client.get("/bmi?weight=70&height=0")
        assert resp.status_code == 400


class TestClientsEndpoint:
    def test_empty_client_list(self, client):
        resp = client.get("/clients")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["clients"] == []

    def test_add_client(self, client):
        resp = client.post("/clients", json={
            "name": "Ravi",
            "age": 28,
            "weight": 75,
            "height": 178,
            "program": "Muscle Gain (MG)"
        })
        data = resp.get_json()
        assert resp.status_code == 201
        assert data["client"]["name"] == "Ravi"
        assert data["client"]["calories"] == 75 * 35

    def test_add_client_without_name(self, client):
        resp = client.post("/clients", json={"age": 25})
        assert resp.status_code == 400

    def test_add_client_empty_name(self, client):
        resp = client.post("/clients", json={"name": "  "})
        assert resp.status_code == 400

    def test_get_client_found(self, client):
        client.post("/clients", json={
            "name": "Priya",
            "age": 30,
            "weight": 60,
            "height": 165,
            "program": "Fat Loss (FL)"
        })
        resp = client.get("/clients/Priya")
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["client"]["name"] == "Priya"

    def test_get_client_not_found(self, client):
        resp = client.get("/clients/Ghost")
        assert resp.status_code == 404

    def test_list_clients_after_adding(self, client):
        client.post("/clients", json={"name": "A", "program": "Beginner (BG)"})
        client.post("/clients", json={"name": "B", "program": "Beginner (BG)"})
        resp = client.get("/clients")
        data = resp.get_json()
        assert len(data["clients"]) == 2


class TestProgressEndpoint:
    def _create_client(self, client):
        client.post("/clients", json={
            "name": "Karthik",
            "weight": 80,
            "program": "Muscle Gain (MG)"
        })

    def test_add_progress(self, client):
        self._create_client(client)
        resp = client.post("/clients/Karthik/progress", json={
            "week": "Week 01 - 2026",
            "adherence": 85
        })
        assert resp.status_code == 201

    def test_get_progress(self, client):
        self._create_client(client)
        client.post("/clients/Karthik/progress", json={
            "week": "Week 01",
            "adherence": 90
        })
        client.post("/clients/Karthik/progress", json={
            "week": "Week 02",
            "adherence": 75
        })
        resp = client.get("/clients/Karthik/progress")
        data = resp.get_json()
        assert resp.status_code == 200
        assert len(data["progress"]) == 2

    def test_progress_for_nonexistent_client(self, client):
        resp = client.post("/clients/Nobody/progress", json={
            "week": "Week 01",
            "adherence": 50
        })
        assert resp.status_code == 404

    def test_get_progress_for_nonexistent_client(self, client):
        resp = client.get("/clients/Nobody/progress")
        assert resp.status_code == 404

    def test_progress_missing_fields(self, client):
        self._create_client(client)
        resp = client.post("/clients/Karthik/progress", json={"week": "Week 01"})
        assert resp.status_code == 400

    def test_progress_invalid_adherence(self, client):
        self._create_client(client)
        resp = client.post("/clients/Karthik/progress", json={
            "week": "Week 01",
            "adherence": "not_a_number"
        })
        assert resp.status_code == 400
