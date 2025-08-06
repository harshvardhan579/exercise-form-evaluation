import os

DATABASE_URL = os.getenv(
  "DATABASE_URL",
  f"sqlite:///{os.path.join(os.getcwd(), 'exercise.db')}"
)

SQUAT_KNEE_THRESHOLD = 90
BICEP_ELBOW_THRESHOLD = 40
BICEP_TORSO_THRESHOLD = 20
