import os
from flask import Flask, request, jsonify, render_template
import database
import agent
from datetime import datetime

# Initialize Flask app
app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

# Ensure database tables exist at startup
database.init_db()

@app.route("/")
def index():
    """Serves the main StudyPulse dashboard webpage."""
    return render_template("index.html")

@app.route("/api/data", methods=["GET"])
def get_dashboard_data():
    """Fetches schedules, alarms, and recent chat history for the dashboard."""
    try:
        alarms = database.get_active_alarms()
        
        # We also want to fetch recently triggered alarms (last 5) to display in history
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM alarms WHERE is_triggered = 1 ORDER BY alarm_time DESC LIMIT 5")
        triggered_alarms = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        schedules = database.get_schedules()
        chat_history = database.get_recent_chat(limit=15)
        
        return jsonify({
            "status": "success",
            "active_alarms": alarms,
            "triggered_alarms": triggered_alarms,
            "schedules": schedules,
            "chat_history": chat_history
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/chat", methods=["POST"])
def chat():
    """Handles chat input, runs the AI agent, executes DB actions, and returns the response."""
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    
    if not user_message:
        return jsonify({"status": "error", "message": "Prompt cannot be empty."}), 400
        
    try:
        # 1. Save user chat message
        database.save_chat_message("user", user_message)
        
        # 2. Get recent chat history to give context to the AI
        history = database.get_recent_chat(limit=5)
        
        # 3. Call the agent brain to parse intent and retrieve action payload
        agent_res = agent.get_agent_response(user_message, chat_history=history[:-1]) # exclude the current message to avoid redundancy
        
        action = agent_res.get("action", "CHAT_ONLY")
        payload = agent_res.get("data", {})
        reply = agent_res.get("reply", "No reply generated.")
        
        # 4. Execute database actions based on agent's intent
        if action == "SET_ALARM":
            msg = payload.get("message", "Study Session Alarm")
            time_str = payload.get("alarm_time")
            if time_str:
                database.add_alarm(msg, time_str)
                
        elif action == "ADD_SCHEDULE":
            subj = payload.get("subject", "General Study")
            day = payload.get("day_of_week", "Monday")
            start = payload.get("start_time", "09:00")
            end = payload.get("end_time", "10:00")
            database.add_schedule(subj, day, start, end)
            
        elif action == "DELETE_ITEM":
            item_type = payload.get("type")
            item_id = payload.get("id")
            if item_type == "alarm" and item_id:
                database.delete_alarm(item_id)
            elif item_type == "schedule" and item_id:
                database.delete_schedule(item_id)
                
        # 5. Save the agent's reply to the chat history database
        database.save_chat_message("agent", reply)
        
        return jsonify({
            "status": "success",
            "action": action,
            "data": payload,
            "reply": reply
        })
        
    except Exception as e:
        error_msg = f"Failed to process request: {str(e)}"
        database.save_chat_message("agent", f"Error: {error_msg}")
        return jsonify({"status": "error", "message": error_msg}), 500

@app.route("/api/delete", methods=["POST"])
def delete_item():
    """Allows manual deletion of schedules or alarms directly from dashboard lists."""
    data = request.get_json() or {}
    item_type = data.get("type")
    item_id = data.get("id")
    
    if not item_type or not item_id:
        return jsonify({"status": "error", "message": "Missing type or id parameters."}), 400
        
    try:
        if item_type == "alarm":
            database.delete_alarm(item_id)
        elif item_type == "schedule":
            database.delete_schedule(item_id)
        else:
            return jsonify({"status": "error", "message": "Invalid type."}), 400
            
        return jsonify({"status": "success", "message": f"Successfully deleted {item_type}."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    print("🚀 Starting StudyPulse web server on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
