import time
import sys
import os
from datetime import datetime
import database

# If on Windows, we can use winsound to make physical beeps when alarms trigger
IS_WINDOWS = sys.platform.startswith("win")
if IS_WINDOWS:
    import winsound

def play_alarm_sound():
    """Plays an alert chime using Windows motherboard/speaker beep APIs if available."""
    if IS_WINDOWS:
        try:
            # Play a pleasant ascending triple-beep sequence
            winsound.Beep(800, 150)
            time.sleep(0.05)
            winsound.Beep(1000, 150)
            time.sleep(0.05)
            winsound.Beep(1200, 300)
        except Exception as e:
            print(f"Could not play hardware beep: {e}")
    else:
        # Fallback on other OS (e.g. system bell character \a)
        sys.stdout.write("\a")
        sys.stdout.flush()

def poll_alarms():
    """
    Main loop checking for active alarms in the database that are scheduled
    for a time earlier than or equal to 'now'.
    """
    print("--------------------------------------------------")
    print("🔔 StudyPulse Background Alarm Daemon Started...")
    print("   Monitoring database for upcoming alarms. Press Ctrl+C to stop.")
    print("--------------------------------------------------")
    
    # Ensure database tables exist
    database.init_db()

    while True:
        try:
            now = datetime.now()
            now_str = now.strftime("%Y-%m-%d %H:%M:%S")
            
            # Fetch active (untriggered) alarms
            active_alarms = database.get_active_alarms()
            
            for alarm in active_alarms:
                # Parse alarm time
                alarm_time = datetime.strptime(alarm["alarm_time"], "%Y-%m-%d %H:%M:%S")
                
                # If current time has passed the alarm scheduled time, trigger it!
                if now >= alarm_time:
                    print(f"\n⏰ [ALERT TRIGGERED] at {now_str}!")
                    print(f"   Message: {alarm['message']}")
                    print(f"   Scheduled for: {alarm['alarm_time']}")
                    
                    # 1. Play audible sound
                    play_alarm_sound()
                    
                    # 2. Mark as triggered in database so we don't trigger it again
                    database.mark_alarm_triggered(alarm["id"])
                    print(f"   Status updated in SQLite database.")
            
            # Check every 5 seconds to reduce CPU usage
            time.sleep(5)
            
        except KeyboardInterrupt:
            print("\n👋 Alarm daemon shutting down. Goodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"Error in alarm daemon loop: {e}")
            time.sleep(10)  # Wait longer before retrying in case of database locks

if __name__ == "__main__":
    poll_alarms()
