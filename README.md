# Exercise Form Evaluation Web App

A Python-based backend service that analyzes user-uploaded squat and bicep-curl videos, computes joint angles using MediaPipe and OpenCV, and returns real-time feedback with annotated screenshots. The frontend (React) is under active development; this repo currently ships a stable backend API and data-logging pipeline.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Running the Server](#running-the-server)
- [Usage](#usage)
  - [Local Function Test](#local-function-test)
  - [API Endpoints](#api-endpoints)
- [Project Status](#project-status)
- [Future Work](#future-work)
- [Contributing](#contributing)
- [License](#license)

## Features

### Video Processing
- Reads user-uploaded MP4 files frame by frame
- Extracts 33 body landmarks with MediaPipe Pose
- Computes joint angles (knee for squats; elbow + torso deviation for curls)

### Rule-Based Evaluation
- Identifies "deepest" squat frame or "peak" curl frame
- Annotates PNG screenshots with green/blue guide lines and angle labels
- Returns human-readable feedback (e.g. "Min knee angle: 85° — Great depth!")

### REST API & Data Logging
- `POST /analyze/` accepts exercise + video file → returns JSON with metrics, feedback, and screenshot path
- `GET /history/` returns past session logs from a SQLite database
- SQLAlchemy automatically creates and manages an `exercise.db` file

### ML/RL Stubs
- Placeholder PyTorch classifier and reinforcement-learning agent ready for future integration

## Architecture

```
┌──────────┐      ┌──────────┐       ┌────────────┐
│ React UI │ <──> │ FastAPI  │ <───> │ SQLite DB  │
│ (WIP)    │      │ Backend  │       │ (SQLAlchemy)│
└──────────┘      └──────────┘       └────────────┘
                         │
                         ▼
                  OpenCV + MediaPipe
                         │
                         ▼
                Joint-Angle Evaluation
```

- **Frontend**: React app (under development)
- **Backend**: FastAPI + Uvicorn server
- **Processing**: OpenCV + MediaPipe Pose
- **Persistence**: SQLite via SQLAlchemy (or PostgreSQL if `DATABASE_URL` is set)
- **ML/RL**: Stub modules (`ml_model.py`, `rl_agent.py`)

## Tech Stack

- **Language**: Python 3.9+
- **Web Framework**: FastAPI
- **ASGI Server**: Uvicorn
- **Computer Vision**: OpenCV, MediaPipe
- **Data Processing**: NumPy
- **Database**: SQLite (default) / PostgreSQL (optional) via SQLAlchemy
- **Optional ML**: PyTorch (stubs)
- **Containerization**: Docker (future)

## Getting Started

### Prerequisites

- Python 3.9 or higher
- git
- (Optional) Docker & Docker Compose

### Installation

1. **Clone the repo**
   ```bash
   git clone https://github.com/your-username/exercise-form-evaluation.git
   cd exercise-form-evaluation
   ```

2. **Create & activate a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # macOS/Linux
   # .\venv\Scripts\activate      # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

- By default, the app uses a local SQLite database file `exercise.db`
- To switch to PostgreSQL or another database, set the environment variable:
  ```bash
  export DATABASE_URL="postgresql://user:pass@host:port/dbname"
  ```
- All other thresholds (e.g. squat depth, elbow bend) live in `config.py`

### Running the Server

```bash
uvicorn main:app --reload
```

Server will be available at http://127.0.0.1:8000.

## Usage

### Local Function Test

Skip the API and test core logic directly:

```bash
python - <<EOF
from video_processor import process_video
print(process_video("sample_videos/your_squat.mp4", "squat"))
EOF
```

You should see a Python dict with:
- `min_angle`
- `feedback`
- `screenshot_path` (e.g. `deepest_squat.png`)

Check that the screenshot file appears in your working directory.

### API Endpoints

#### Analyze Video

```bash
curl -X POST http://127.0.0.1:8000/analyze/ \
  -F exercise=squat \
  -F file=@sample_videos/your_squat.mp4
```

**Response JSON:**
```json
{
  "min_angle": 85.3,
  "feedback": "Great depth! Min knee angle: 85.3°.",
  "ml_prediction": "correct",
  "rl_action": "maintain_form",
  "screenshot_path": "deepest_squat.png"
}
```

#### View History

```bash
curl http://127.0.0.1:8000/history/
```

Returns an array of past session records.

## Project Status

- **Backend**: Stable and fully functional (video analysis, API, data logging)
- **Frontend**: Under active development; experiencing CORS and overlay alignment issues

## Future Work

- Finalize and deploy the React frontend with proper error handling and responsive overlays
- Replace rule-based scoring with a trained PyTorch model for greater accuracy
- Implement and train the reinforcement-learning agent to personalize feedback
- Add support for more exercises (deadlift, overhead press)
- Containerize with Docker & deploy to AWS, GCP, or Azure

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -m "Add feature"`)
4. Push to your branch (`git push origin feature/YourFeature`)
5. Open a Pull Request
