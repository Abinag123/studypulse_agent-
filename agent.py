import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from a local .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

import re
from datetime import timedelta

def get_mock_agent_response(user_input):
    """
    Offline/fallback rule-based parser that handles basic reminders and scheduling 
    without needing an API key. Helpful for testing and studying.
    """
    user_input_lower = user_input.lower()
    
    # 1. Parse Reminders/Alarms
    # Handles: "set alarm in X minutes to do Y" or "remind me to Y in X minutes"
    if "alarm" in user_input_lower or "remind" in user_input_lower or "alert" in user_input_lower:
        minutes = 5  # default
        # Search for digits before "minute" or "min" or "m"
        match_min = re.search(r'in\s+(\d+)\s*(minute|min|m)', user_input_lower)
        if match_min:
            minutes = int(match_min.group(1))
            
        # Extract reminder message
        msg = "Study Session Reminder"
        # Try to extract message between "to" and "in", or after "to"
        match_msg = re.search(r'(?:remind me to|alarm to|alert to)\s+(.*?)(?:\s+in\s+\d+|\Z)', user_input_lower)
        if match_msg:
            msg = match_msg.group(1).strip()
        else:
            # Fallback: remove common words
            msg = user_input.replace("set alarm", "").replace("remind me to", "").replace("remind me", "").strip()
            if not msg:
                msg = "Study Session"

        # Calculate time
        alarm_time = datetime.now() + timedelta(minutes=minutes)
        alarm_time_str = alarm_time.strftime("%Y-%m-%d %H:%M:%S")
        
        return {
            "action": "SET_ALARM",
            "data": {
                "message": msg,
                "alarm_time": alarm_time_str
            },
            "reply": f"🤖 **(Offline Mode)** Scheduled a reminder to *\"{msg}\"* in **{minutes} minutes** (at {alarm_time_str})."
        }
        
    # 2. Parse Weekly Schedule Timetable
    # Handles: "schedule X on Monday from 14:00 to 16:00"
    if "schedule" in user_input_lower or "timetable" in user_input_lower or "study" in user_input_lower:
        # Check for weekday
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        day_found = None
        for d in days:
            if d in user_input_lower:
                day_found = d.capitalize()
                break
                
        # Look for time slots like "14:00 to 16:00" or "14:00 - 16:00" or "at 14:00"
        times = re.findall(r'(\d{1,2}:\d{2})', user_input_lower)
        start_time = "09:00"
        end_time = "10:00"
        if len(times) >= 2:
            start_time = times[0]
            end_time = times[1]
        elif len(times) == 1:
            start_time = times[0]
            # assume 1 hour duration
            try:
                h, m = map(int, start_time.split(':'))
                end_time = f"{(h+1)%24:02d}:{m:02d}"
            except:
                pass
                
        # Extract subject
        subject = "General Study"
        match_subj = re.search(r'(?:schedule|study)\s+([^on|from|at|in]+)', user_input_lower)
        if match_subj:
            candidate = match_subj.group(1).strip()
            # Clean up candidate
            candidate = candidate.replace("weekly", "").replace("session", "").strip()
            if candidate and len(candidate) > 2:
                subject = candidate.title()
                
        if day_found:
            return {
                "action": "ADD_SCHEDULE",
                "data": {
                    "subject": subject,
                    "day_of_week": day_found,
                    "start_time": start_time,
                    "end_time": end_time
                },
                "reply": f"🤖 **(Offline Mode)** Added recurring schedule slot: **{subject}** every **{day_found}** from **{start_time}** to **{end_time}**."
            }

    # 3. Fallback CHAT_ONLY message
    return {
        "action": "CHAT_ONLY",
        "data": {},
        "reply": "🤖 **(Offline Demo Mode)**\n\nYou do not have an API key configured. You can still test my scheduler by typing commands such as:\n* *\"remind me to study machine learning in 2 minutes\"*\n* *\"schedule python study on Monday from 14:00 to 16:00\"*\n\n**To get your FREE Gemini API Key:**\n1. Visit [Google AI Studio](https://aistudio.google.com/)\n2. Log in with your Google account and click **Get API Key**.\n3. Create a key and add it to your `.env` file in the project folder."
    }

def get_agent_response(user_input, chat_history=None):
    """
    Sends the user's prompt along with system instructions to the Gemini API,
    demanding a structured JSON response to automate scheduling tasks.
    """
    if not GEMINI_API_KEY:
        return get_mock_agent_response(user_input)

    
    current_time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S (Day: %A)")
    
    # Format chat history for context if available
    history_context = ""
    if chat_history:
        history_context = "\n".join([f"{h['role'].upper()}: {h['message']}" for h in chat_history])
        history_context = f"\nRecent Chat History:\n{history_context}\n"

    system_instruction = f"""
You are "StudyPulse Agent", a smart scheduling agent for a data science student.
The user's local date and time is: {current_time_str}.

You MUST analyze the user's input and classify it into one of these actions:
1. "SET_ALARM": The user wants to set a reminder or alarm for a specific time or in a relative delay (e.g. "in 5 minutes", "tomorrow at 8 AM", "at 3:00 PM today").
2. "ADD_SCHEDULE": The user wants to add a recurring slot to their weekly timetable (e.g. "Schedule Linear Algebra every Monday from 10:00 to 12:00").
3. "GET_ALL": The user wants to see their timetable, alarms, or check what they need to do.
4. "DELETE_ITEM": The user wants to clear or cancel a specific alarm or schedule.
5. "CHAT_ONLY": The user is asking general questions, study advice, or talking about other subjects (e.g. "what is pandas?", "give me study advice").

You must reply with a JSON object ONLY. Use the following JSON schema:
{{
  "action": "SET_ALARM" | "ADD_SCHEDULE" | "GET_ALL" | "DELETE_ITEM" | "CHAT_ONLY",
  "data": {{
    // Fill this only if action is SET_ALARM:
    "message": "What the reminder is about (e.g., 'Study linear regression')",
    "alarm_time": "YYYY-MM-DD HH:MM:SS" (Calculate the target date & time carefully using current time: {current_time_str})

    // Fill this only if action is ADD_SCHEDULE:
    "subject": "Name of the topic/study subject",
    "day_of_week": "Monday" | "Tuesday" | "Wednesday" | "Thursday" | "Friday" | "Saturday" | "Sunday",
    "start_time": "HH:MM" (24-hour format),
    "end_time": "HH:MM" (24-hour format)

    // Fill this only if action is DELETE_ITEM:
    "type": "alarm" | "schedule",
    "id": 123 (the ID of the item to delete)
  }},
  "reply": "A helpful, friendly conversational response confirming the action or answering the query."
}}

Strict constraints:
- Ensure alarm_time is formatted exactly as 'YYYY-MM-DD HH:MM:SS'. If they say "in 15 minutes", compute the exact datetime 15 minutes from now.
- If the user says "remind me to..." or "set alarm for...", use action "SET_ALARM".
- Output ONLY the raw JSON string. Do not wrap in ```json ... ``` formatting.
"""

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{system_instruction}\n{history_context}\nUser Input: {user_input}"}
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json"  # Forces the model to return valid JSON
        }
    }
    
    try:
        response = requests.post(url, headers=headers, params=params, json=payload, timeout=10)
        response.raise_for_status()
        result_json = response.json()
        
        # Extract text from API response structure
        generated_text = result_json["candidates"][0]["content"]["parts"][0]["text"].strip()
        
        # Parse text into Python dict
        parsed_response = json.loads(generated_text)
        return parsed_response
        
    except Exception as e:
        print(f"Agent error: {e}")
        return {
            "action": "CHAT_ONLY",
            "data": {},
            "reply": f"Sorry, I ran into an issue communicating with the AI model. Error: {str(e)}"
        }

if __name__ == "__main__":
    # Test block
    print("Testing agent parsing...")
    # Fill in a dummy test key or instructions
    test_inputs = [
        "set an alarm in 10 minutes to take a break",
        "schedule machine learning study on Wednesday from 14:00 to 16:30",
        "what is my schedule?",
        "hi agent, how are you?"
    ]
    for prompt in test_inputs:
        print(f"\nPrompt: '{prompt}'")
        res = get_agent_response(prompt)
        print(json.dumps(res, indent=2))
