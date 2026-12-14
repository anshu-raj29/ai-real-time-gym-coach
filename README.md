# AI Real-time Gym Coach

AI Real-time Gym Coach is a Streamlit application that uses MediaPipe pose
tracking to analyze workout form through a live webcam feed. It tracks reps and
sets, stores workout history locally, and can provide short AI voice coaching
cues during a session.

## 🚀 Live Demo

**Live App:** https://ai-real-time-gym-coach-2k26.streamlit.app/

## Features

- Real-time webcam-based pose detection with `streamlit-webrtc`
- Exercise-specific rep counting and form metrics
- Support for squats, push-ups, dumbbell biceps curls, shoulder press, and
  lunges
- Workout planning with target sets and reps
- Local user login and workout history stored in SQLite
- Optional Groq-powered AI coaching feedback with text-to-speech audio
- Static landing page included in `LandingPage/`

## Project Structure

```text
.
├── LandingPage/          # Static HTML/CSS marketing page
├── Main App/             # Streamlit application
│   ├── core/             # Shared exercise abstractions
│   ├── detectors/        # Exercise-specific pose logic
│   ├── ml_models/        # MediaPipe pose model
│   ├── services/         # Auth, coaching, persistence, tracking, UI, vision
│   ├── static/           # App styling and fonts
│   ├── main.py           # Streamlit entry point
│   ├── packages.txt      # System packages for deployment platforms
│   └── requirements.txt  # Python dependencies
└── README.md
```

## Requirements

- Python 3.10 or newer
- Webcam access
- A modern browser
- Optional: a Groq API key for AI coaching responses

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/anshu-raj29/ai-real-time-gym-coach.git
   cd ai-real-time-gym-coach
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   On macOS or Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r "Main App/requirements.txt"
   ```

4. Add optional AI coaching credentials.

   Create `.streamlit/secrets.toml` or set an environment variable:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

## Run the App

From the `Main App` directory:

```bash
cd "Main App"
streamlit run main.py
```

Open the local URL shown by Streamlit, enter a username, choose an exercise,
set your target sets and reps, and start the workout. Allow camera access when
the browser asks.

## Deployment Notes

For Streamlit Community Cloud or similar platforms:

- Use `Main App/main.py` as the app entry point.
- Keep `Main App/requirements.txt` for Python dependencies.
- Keep `Main App/packages.txt` for required Linux system packages.
- Store `GROQ_API_KEY` in the platform's secrets manager instead of committing
  it to the repository.

## Data Storage

The app creates a local SQLite database at `Main App/data.db` to store users
and exercise records. This file is intentionally ignored by Git.

## Tech Stack

- Streamlit
- streamlit-webrtc
- MediaPipe
- OpenCV
- pandas
- Groq API
- gTTS

## Author

Built by Anshu Raj.
