import os
import shutil

def main():
    # Get user desktop path dynamically
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.exists(desktop_path):
        # Fallback to OneDrive Desktop if OneDrive is active
        desktop_path = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
    
    src_dir = os.path.dirname(os.path.abspath(__file__))
    
    files_to_copy = [
        "Optimized_Resume_Data_Scientist.pdf",
        "Optimized_Resume_Full_Stack_AI_Engineer.pdf",
        "Difficulty_Analysis.md"
    ]
    
    print(f"Target Desktop: {desktop_path}")
    
    for filename in files_to_copy:
        src_path = os.path.join(src_dir, filename)
        dest_path = os.path.join(desktop_path, filename)
        
        if os.path.exists(src_path):
            try:
                shutil.copy2(src_path, dest_path)
                print(f"Successfully copied {filename} to Desktop.")
            except Exception as e:
                print(f"Error copying {filename}: {e}")
        else:
            print(f"Source file not found: {src_path}")

if __name__ == "__main__":
    main()
