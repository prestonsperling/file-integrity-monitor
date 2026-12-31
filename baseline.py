import os
import tempfile
import uuid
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

    for file_path, metadata in file_hashes.items():
        
        if not isinstance(file_path, str) or not file_path.strip():
            return False
        
        if not isinstance(metadata, dict):
            return False 
        
        if set(metadata) != {
            "sha256", "permissions", "uid", "gid"
        }:
            return False
        
        file_hash = metadata["sha256"]
        permissions = metadata["permissions"]
        uid = metadata["uid"]
        gid = metadata["gid"]

        if not isinstance(file_hash, str):
            return False
        
        if not re.fullmatch(r"[a-f0-9]{64}", file_hash):
            return False
        
        if not isinstance(permissions, str):
            return False
        
        if not re.fullmatch(r"[0-7]{4}", permissions):
            return False
        
        if type(uid) is not int or uid < 0:
            return False
        if type(gid) is not int or gid < 0:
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
    

def generate_hmac(file_hashes, key, scope=None):
    baseline_data = json.dumps(
        {
            "files": file_hashes,
            "scope": scope
        },
        sort_keys=True,
        separators=(",", ":")
    ) .encode("utf-8")

    return hmac.new(
        key,
        baseline_data,
        hashlib.sha256
    ).hexdigest()
    

def write_baseline(path, file_hashes, key, replace=False, scope=None):
    if not validate_baseline(file_hashes):
        raise ValueError("Invalid baseline data.")
    
    baseline = {
        "files": file_hashes,
        "scope": scope,
        "hmac": generate_hmac(file_hashes, key, scope)
    }

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            dir=path.parent,
            prefix=".fim-",
            suffix=".tmp",
            delete=False,
            encoding="utf-8"
        ) as file:
            
            temp_path = Path(file.name)

            json.dump(baseline, file, indent=4)

            file.flush()
            os.fsync(file.fileno())

        if replace:
            os.replace(temp_path, path)
        else:
            os.link(temp_path, path)

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

def save_baseline(file_hashes, scope=None):
    key = load_key()

    write_baseline(
        BASELINE_PATH,
        file_hashes,
        key,
        scope=scope
    )

    print("Authenicated baseline saved successfully.")


def load_baseline(announce=True, scope=None):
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
        
        if "scope" not in baseline:
            raise BaselineError(
                "Baseline uses an older format."
        )

        stored_scope = baseline["scope"]

        key = load_key()

        calculated_hmac = generate_hmac(
            file_hashes,
            key,
            stored_scope
        )

        if not hmac.compare_digest(stored_hmac, calculated_hmac):
            raise BaselineAuthenticationError(
                "Baseline authentication failed."
            )
        
        if stored_scope != scope:
            raise BaselineError(
                "Monitoring configuration does not match baseline."
            )
    
        if announce:
            print("Baseline authentication successful.")

        if stored_scope != scope:
            raise BaselineError(
                "Monitoring configuration does not match baseline."
            )

        return file_hashes
    
    except FileNotFoundError as error:
        raise BaselineError(str(error)) from error
    
    except json.JSONDecodeError:
        raise BaselineError(
            "Baseline file is invalid."
        ) from error
    
    except (OSError, ValueError) as error:
        raise BaselineError(str(error)) from error

    
def update_baseline(file_hashes, expected_baseline, scope=None):
    if not validate_baseline(file_hashes):
        raise BaselineError("Invalid baseline data.")
    
    old_baseline = load_baseline(scope=scope)

    if old_baseline != expected_baseline:
        raise BaselineError(
            "Baseline changed during update."
        )
    
    key = load_key()

    backup_path = BASELINE_PATH.with_name(
        f"baseline_backup_{uuid.uuid4().hex}.json"
    )

    write_baseline(
        backup_path,
        old_baseline,
        key,
        scope=scope
    )

    write_baseline(
        BASELINE_PATH,
        file_hashes,
        key,
        replace=True,
        scope=scope
    )

    print("Baseline backup saved:", backup_path)
    print("Baseline updated successfully.")

    return backup_path