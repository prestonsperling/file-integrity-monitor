import json
import re
import hmac
import hashlib
from pathlib import Path

class BaselineError(Exception):
    pass

class BaselineAuthenticationError(BaselineError):
    pass

BASELINE_PATH = Path("baseline.json")

KEY_PATH = (
    Path.home()
    / ".config"
    / "file_integrity_monitor"
    / "baseline.key"
)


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

            
def load_key():
    if not KEY_PATH.exists():
        raise FileNotFoundError("Secret key not found.")
    
    if KEY_PATH.stat().st_mode & 0o077:
        raise PermissionError("Secret key permissions are too open.")
    
    key = KEY_PATH.read_bytes()

    if len(key) != 32:
        raise ValueError("Invalid secret key length")
    
    return key
    

def generate_hmac(file_hashes, key):
    baseline_data = json.dumps(
        file_hashes,
        sort_keys=True,
        separators=(",", ":")
    ) .encode("utf-8")

    return hmac.new(
        key,
        baseline_data,
        hashlib.sha256
    ).hexdigest()
    

def save_baseline(file_hashes):
    if not validate_baseline(file_hashes):
        raise ValueError("Invalid baseline data.")
    
    key = load_key()

    baseline = {
        "files": file_hashes,
        "hmac": generate_hmac(file_hashes, key)
    }

    with open(BASELINE_PATH, "x") as file:
        json.dump(baseline, file, indent=4)

    print("Authenticated baseline saved successfully.")


def load_baseline():
    try:
        with open(BASELINE_PATH, "r") as file:
            baseline = json.load(file)

        if not isinstance(baseline, dict):
            print("Error: Invalid baseline structure.")
            return None

        file_hashes = baseline.get("files")
        stored_hmac = baseline.get("hmac")

        if not validate_baseline(file_hashes):
            raise BaselineError("Invalid baseline data.")

        if not isinstance(stored_hmac, str):
            raise BaselineAuthenticationError(
                "Missing or invalid HMAC"
            )
        
        if not re.fullmatch(r"[a-f0-9]{64}", stored_hmac):
            raise BaselineAuthenticationError(
                "Invalid HMAC format"
            )
        
        key = load_key()
        calculated_hmac = generate_hmac(file_hashes, key)

        if not hmac.compare_digest(stored_hmac, calculated_hmac):
            raise BaselineAuthenticationError(
                "Baseline authentication failed."
            )
    
        print("Baseline authentication sucessful.")

        return file_hashes
    
    except FileNotFoundError as error:
        raise BaselineError(str(error)) from error
    
    except json.JSONDecodeError:
        raise BaselineError(
            "Baseline file is invalid."
        ) from error
    
    except (OSError, ValueError) as error:
        raise BaselineError(str(error)) from error

        