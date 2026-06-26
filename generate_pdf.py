import os
import sys
from datetime import datetime

try:
    from fpdf import FPDF
except ImportError:
    print("Error: 'fpdf2' is not installed. Please run: pip install fpdf2")
    sys.exit(1)

class StudyPulsePDF(FPDF):
    def header(self):
        # Header is not drawn on the cover page (Page 1)
        if self.page_no() == 1:
            return
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'StudyPulse: Complete AI Agent Guide', border=0, align='L')
        self.cell(0, 10, f'Page {self.page_no()}', border=0, align='R')
        self.set_draw_color(200, 200, 200)
        self.line(10, 20, 200, 20)
        self.ln(15)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, 'Created for Data Science Student Project | Python, SQLite, Flask', align='C')

    def chapter_title(self, label):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(79, 70, 229)  # Purple theme
        self.cell(0, 8, label, 0, 1, 'L')
        self.ln(4)

    def chapter_body(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 6, text)
        self.ln(6)
        
    def code_box(self, code_text):
        self.set_font('Courier', '', 9)
        self.set_text_color(243, 244, 246)  # slate 100
        self.set_fill_color(30, 41, 59)      # slate 800
        # Multi_cell with background fill
        self.multi_cell(0, 5, code_text, fill=True)
        self.ln(6)
        self.set_text_color(30, 30, 30)  # reset

def create_documentation_pdf(output_path):
    pdf = StudyPulsePDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # ------------------ PAGE 1: COVER PAGE ------------------
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(79, 70, 229)
    pdf.cell(0, 15, 'StudyPulse', ln=True, align='C')
    
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 10, 'Complete AI Agent Developer & Architectural Guide', ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_draw_color(124, 58, 237)
    pdf.set_line_width(1)
    pdf.line(50, 90, 160, 90)
    pdf.ln(25)
    
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(51, 65, 85)
    meta_info = [
        ("Project Type:", "AI Scheduler & Alarm Agent"),
        ("Created For:", "Data Science Student Project"),
        ("Environment:", "Python 3.14, SQLite, Flask, Web Audio API"),
        ("Date Created:", datetime.now().strftime("%Y-%m-%d")),
        ("Status:", "Fully Operational (Offline Fallback Supported)")
    ]
    for label, val in meta_info:
        pdf.cell(50)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(30, 6, label)
        pdf.set_font('Helvetica', '', 10)
        pdf.cell(0, 6, val, ln=True)
    
    # ------------------ PAGE 2: INTRODUCTION ------------------
    pdf.add_page()
    pdf.chapter_title('1. What is an AI Agent?')
    pdf.chapter_body(
        "In the context of computer science, an AI Agent is an autonomous software system that senses its "
        "environment, makes decisions using a reasoning engine (such as a Large Language Model like Gemini), "
        "and takes actions using external tools to achieve specific goals.\n\n"
        "Unlike standard chatbots (which only respond to questions), an agent has agency. It can read and "
        "write to database records, execute system scripts, trigger alarms, and handle error correction. "
        "This project is a perfect entry point for a data science student to understand how LLMs interact "
        "with local systems."
    )
    
    pdf.chapter_title('2. The Architecture & Flow')
    pdf.chapter_body(
        "StudyPulse works as a unified system with three layers:\n"
        "1. Web Dashboard UI: An interactive front-end constructed using HTML, Vanilla CSS, and JS.\n"
        "2. Backend Flask Server (app.py): Exposes REST APIs, manages database interactions, and executes the AI agent.\n"
        "3. Background Daemon (daemon.py): A dedicated background loop checking for active alarms and ringing sound alerts."
    )
    
    # ------------------ PAGE 3: SERVERS EXPLAINED ------------------
    pdf.add_page()
    pdf.chapter_title('3. The Servers Used in the Project')
    pdf.chapter_body(
        "To make this application run, we rely on three distinct server concepts. Understanding these is "
        "fundamental for data science and web engineering:\n\n"
        "3.1 Flask Web Server (app.py)\n"
        "Flask is a micro web framework written in Python. It acts as our HTTP Application Server. It listens "
        "on local port 5000 (http://127.0.0.1:5000). When you click 'Send' in the UI, Flask receives your "
        "request, coordinates with the database and AI module, and returns a JSON response.\n\n"
        "3.2 Background Alarm Daemon (daemon.py)\n"
        "This is an asynchronous polling server (also called a daemon). It does not listen to network requests. "
        "Instead, it directly queries the database in an infinite loop every few seconds. Its single job "
        "is to check if an alarm's scheduled time has arrived and play a hardware beep if true. By separating "
        "this from the Flask server, we ensure the web interface never lags or freezes when an alarm goes off.\n\n"
        "3.3 SQLite Storage Server (study_pulse.db)\n"
        "Unlike Postgres or MySQL, which run as standalone network servers, SQLite is a serverless relational "
        "database. The entire database is stored in a single file on your disk. Python's built-in sqlite3 library "
        "acts as the embedded query server, allowing rapid structured reading and writing of scheduling tables."
    )

    # ------------------ PAGE 4: CODE EXPLANATION ------------------
    pdf.add_page()
    pdf.chapter_title('4. Codebase Breakdown')
    
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(0, 6, "4.1 database.py: Database Storage Helpers", ln=True)
    pdf.chapter_body(
        "This file defines the SQL schemas. It creates three tables:\n"
        "- 'alarms': stores messages, timestamps, and an 'is_triggered' status flag (0 or 1).\n"
        "- 'schedules': stores weekly repeating study blocks.\n"
        "- 'chat_history': logs recent chats to give context to the LLM."
    )
    
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(0, 6, "4.2 agent.py: AI Brain & Intent Classifier", ln=True)
    pdf.chapter_body(
        "If a Gemini API key is available, the agent calls the model, instructing it to output structured JSON "
        "describing the action (e.g. SET_ALARM, ADD_SCHEDULE). If offline, it falls back to a regex pattern "
        "matcher that scans for keywords like 'alarm', 'in 5 minutes', and weekdays."
    )
    
    # ------------------ PAGE 5: FRONTEND EXPLANATION ------------------
    pdf.add_page()
    pdf.chapter_title('5. Frontend & Alerts')
    pdf.chapter_body(
        "5.1 Browser Web Audio API\n"
        "Modern web browsers block websites from playing sounds automatically to prevent spam. To bypass this, "
        "the frontend dashboard uses the HTML5 Web Audio API. When you send a message, it initializes an AudioContext. "
        "When the Flask server notifies the javascript that an alarm is active, the browser plays an ascending "
        "3-tone synthesizer beep and displays a glassmorphic alert modal.\n\n"
        "5.2 Polling Loop\n"
        "The javascript file (app.js) runs a setInterval loop every 5 seconds. It fetches active alarms and "
        "timetable records from the server, updates the calendar display, and checks if any alarms have recently "
        "been flagged as triggered by the daemon."
    )
    
    pdf.chapter_title('6. How to Run in VSCode')
    pdf.chapter_body(
        "1. Open VSCode and open the 'studypulse_agent' folder.\n"
        "2. Open a new terminal inside VSCode and run: pip install -r requirements.txt\n"
        "3. (Optional) Create a .env file and add: GEMINI_API_KEY=your_key_here\n"
        "4. Click on the Run & Debug tab (Ctrl+Shift+D).\n"
        "5. Select 'Run StudyPulse System (Server + Daemon)' and click Play.\n"
        "6. Open http://127.0.0.1:5000 in your browser."
    )

    pdf.output(output_path)
    print(f"PDF successfully created at: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_path = sys.argv[1]
    else:
        target_path = os.path.join(os.path.dirname(__file__), "StudyPulse_Documentation.pdf")
    create_documentation_pdf(target_path)
