import json
import re


def validate_baseline(file_hashes):
    if not isinstance(file_hashes, dict):
        return False

    for file_path, file_hash in file_hashes.items():
        if not isinstance(file_path, str) or not file_path.strip():
            return False
        
        if not isinstance(file_hash, str):
            return False 
        
        if not re.fullmatch(r"[a-f0-9]{64}", file_hash):
            return False
        
    return True

            

def save_baseline(file_hashes):
    if not validate_baseline(file_hashes):
        raise ValueError("Invalid baseline data.")
    
    with open("baseline.json", "w") as file:
        json.dump(file_hashes, file, indent=4)

    print("Baseline saved successfully.")


def load_baseline():
    try:
        with open("baseline.json", "r") as file:
            file_hashes = json.load(file)

        if not validate_baseline(file_hashes):
            print("Error: Baseline contains invalid data.")
            return None

        return file_hashes
            
    except FileNotFoundError:
        print("error: No baseline found.")
        return None
    
    except json.JSONDecodeError:
        print("Error: Baseline file is invalid.")
        return None