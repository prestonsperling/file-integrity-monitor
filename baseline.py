import json


def save_baseline(file_hashes):
    with open("baseline.json", "w") as file:
        json.dump(file_hashes, file, indent=4)

    print("Baseline saved successfully.")


def load_baseline():
    try:
        with open("baseline.json", "r") as file:
            return json.load(file)
        
    except FileNotFoundError:
        print("error: No baseline found.")
        return None
    
    except json.JSONDecodeError:
        print("Error: Baseline file is invalid.")
        return None