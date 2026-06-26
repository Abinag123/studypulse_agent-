# StudyPulse: AI-Driven Study Scheduler & Intelligent Agent

StudyPulse is an autonomous, full-stack scheduling assistant that enables users to manage tasks, alarms, and timetables using natural language prompts. It integrates Large Language Models (LLMs) via the Gemini API to parse natural language intent, with a robust rule-based regex engine as an offline fallback.

---

## 🚀 Key Features

*   **Intelligent Intent Parsing (AI-Powered):** Automatically classifies natural language requests (e.g., *"Set a math study alarm for 5 PM"*) using the Gemini API and translates them into structured SQLite database entries.
*   **100% Offline Fallback:** Uses regular expression (RegEx) matching and datetime delta arithmetic to parse requests locally if the internet connection is offline.
*   **Asynchronous Alert Daemon:** Runs a background polling loop to query upcoming alarms and trigger hardware-level audio alerts (`winsound`) when tasks expire.
*   **Responsive Web Dashboard:** A glassmorphic frontend UI utilizing HTML5, CSS3 Grid/Flexbox, and Javascript.
*   **Web Audio API Integration:** Synthesizes custom chime sounds in the browser to alert users in real time.

---

## 🛠️ Technology Stack

*   **Backend:** Python 3.14, Flask (REST APIs)
*   **Database:** SQLite (Relational, serverless)
*   **AI Engine:** Google Gemini API (developer key required)
*   **Frontend:** HTML5, CSS3, Javascript (ES6), HTML5 Web Audio API
*   **System Daemons:** Python Multi-threading (Asynchronous daemon polling loop)

---

## 📁 Project Structure

```text
studypulse_agent/
│
├── app.py                 # Core Flask Web Server (API Endpoints & Routing)
├── agent.py               # AI Agent Logic (Gemini API Integration & Regex Fallback)
├── daemon.py              # Asynchronous Background Alarm Daemon
├── database.py            # Database Schema and SQL Helper Queries
├── generate_pdf.py        # PDF Documentation Compiler
├── requirements.txt       # Project Dependency List
│
├── templates/
│   └── index.html         # Main Web Dashboard Interface
│
└── static/
    ├── css/               # Application Styling
    └── js/                # Web Dashboard Interactivity & Web Audio Controllers
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/studypulse-agent.git
cd studypulse-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file in the root directory and add your Gemini API Key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run the Application
You can run the web server and the background alarm daemon concurrently using:
```bash
python app.py
```
Then start the background daemon:
```bash
python daemon.py
```
Open your browser and navigate to `http://127.0.0.1:5000` to access the dashboard.

---

## 💡 System Architecture

```mermaid
graph TD
    A[User UI Dashboard] -->|Send Prompt| B[Flask Server: app.py]
    B -->|Classify Intent| C[AI Agent: agent.py]
    C -->|API Request| D[Gemini API]
    C -->|Fallback Regex| E[Offline Parsing Engine]
    D & E -->|Structured Data| F[(SQLite Database)]
    G[Background Daemon: daemon.py] -->|Poll Database| F
    G -->|Trigger Alert| H[Hardware Beeps & UI Sound]
```
