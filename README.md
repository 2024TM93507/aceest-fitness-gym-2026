# Aceest Fitness & Gym - CI/CD Pipeline

A Flask-based fitness and gym management web application with a fully automated CI/CD pipeline using GitHub Actions, Docker, and Jenkins.

**Course:** Introduction to DevOps (CSIZG514 / SEZG514 / SEUSZG514) - S2-25
**Assignment:** 1 - Implementing Automated CI/CD Pipelines

---

## Application Overview

Aceest Fitness & Gym is a web application that provides:

- **Fitness Programs** - Fat Loss, Muscle Gain, and Beginner programs with workout and nutrition plans
- **Calorie Estimator** - Calculates daily calorie targets based on body weight and selected program
- **BMI Calculator** - Computes BMI with health category classification
- **Client Management** - Register clients, assign programs, and track profiles
- **Progress Tracking** - Log and retrieve weekly adherence data per client
- **Health Check** - `/health` endpoint for pipeline liveness probes

---

## Project Structure

```
aceest-fitness-gym/
├── app.py                        # Flask application (routes + business logic)
├── test_app.py                   # Pytest test suite (45 tests)
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker container definition
├── Jenkinsfile                   # Jenkins pipeline configuration
├── .github/
│   └── workflows/
│       └── main.yml              # GitHub Actions CI/CD workflow
├── templates/
│   └── index.html                # Home page template
├── .gitignore
└── .dockerignore
```

---

## Local Setup & Execution

### Prerequisites

- Python 3.11+
- pip
- Docker (optional, for containerized runs)

### 1. Clone the Repository

```bash
git clone https://github.com/<YOUR_USERNAME>/aceest-fitness-gym.git
cd aceest-fitness-gym
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python app.py
```

The app starts at `http://localhost:5000`. Open it in a browser to see the home page with program cards and API documentation.

### 4. Example API Calls

```bash
# List programs
curl http://localhost:5000/programs

# Get calorie estimate
curl "http://localhost:5000/calories?weight=70&program=Fat%20Loss%20(FL)"

# Calculate BMI
curl "http://localhost:5000/bmi?weight=70&height=175"

# Add a client
curl -X POST http://localhost:5000/clients \
  -H "Content-Type: application/json" \
  -d '{"name":"Ravi","age":28,"weight":75,"height":178,"program":"Muscle Gain (MG)"}'

# Log progress
curl -X POST http://localhost:5000/clients/Ravi/progress \
  -H "Content-Type: application/json" \
  -d '{"week":"Week 01","adherence":85}'
```

---

## Running Tests

### Run the full Pytest suite

```bash
pytest test_app.py -v
```

This runs 45 tests covering:
- **Unit tests** - `calculate_calories()`, `calculate_bmi()`, `get_program()`, `list_programs()`
- **Integration tests** - All REST API endpoints including error/edge cases

### Run the linter

```bash
flake8 app.py --max-line-length=120
```

---

## Docker

### Build the image

```bash
docker build -t aceest-fitness-gym:latest .
```

### Run the container

```bash
docker run -p 5000:5000 aceest-fitness-gym:latest
```

### Run tests inside Docker

```bash
docker run --rm aceest-fitness-gym:latest python -m pytest test_app.py -v
```

---

## CI/CD Pipeline

### GitHub Actions (`.github/workflows/main.yml`)

Triggered on every `push` or `pull_request` to `main`. The pipeline has two jobs:

1. **build-and-test**
   - Checks out code
   - Sets up Python 3.11
   - Installs dependencies
   - Runs `flake8` lint checks on `app.py` and `test_app.py`
   - Runs the full `pytest` suite

2. **docker-build** (runs after build-and-test passes)
   - Builds the Docker image
   - Runs the Pytest suite inside the container to validate the containerized environment

### Jenkins (`Jenkinsfile`)

The Jenkins pipeline performs the BUILD phase with these stages:

1. **Clone Repository** - Pulls latest code from GitHub
2. **Install Dependencies** - Installs Python packages from `requirements.txt`
3. **Lint** - Runs `flake8` syntax and style checks
4. **Run Tests** - Executes the full Pytest suite
5. **Build Docker Image** - Builds the Docker container

#### Jenkins Setup Notes

1. Install Jenkins and ensure Python 3.11+ and Docker are available on the Jenkins agent
2. Create a new Pipeline project in Jenkins
3. Point the pipeline to the repository URL or paste the Jenkinsfile contents
4. Update the `git url` in the Jenkinsfile with your actual GitHub repository URL
5. Trigger a build manually or configure a webhook from GitHub

---

## Version History

The application evolved through multiple versions:

| Version | Description |
|---------|-------------|
| 1.0 | Basic tkinter program viewer with workout/diet display |
| 1.1 | Added client profile inputs, calorie calculation, save/reset |
| 1.1.2 | Client list table, CSV export, matplotlib charts |
| 2.0.1 | SQLite database integration for persistent storage |
| 2.2.1 | Added matplotlib progress chart visualization |
| 2.2.4 | Body metrics, workout logging, BMI calculator, analytics |
| 3.1.2 | Login system, AI program generator, PDF reports |
| 3.2.4 | Refactored architecture with modular DB init |
| **Flask** | **Converted to Flask web app for CI/CD deployment** |

---

## Technologies Used

- **Python 3.11** - Core language
- **Flask** - Web framework
- **Pytest** - Testing framework
- **Flake8** - Linter
- **Docker** - Containerization
- **GitHub Actions** - CI/CD automation
- **Jenkins** - Build server
- **Git/GitHub** - Version control
