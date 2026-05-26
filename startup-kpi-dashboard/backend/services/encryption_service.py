import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

_fernet_key = os.getenv("FERNET_KEY")
if not _fernet_key:
    _fernet_key = Fernet.generate_key().decode()
    # Write back to .env for persistence
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    with open(env_path, "r") as f:
        content = f.read()
    content = content.replace("FERNET_KEY=", f"FERNET_KEY={_fernet_key}")
    with open(env_path, "w") as f:
        f.write(content)

_fernet = Fernet(_fernet_key.encode() if isinstance(_fernet_key, str) else _fernet_key)


def encrypt_value(value: str) -> str:
    return _fernet.encrypt(value.encode()).decode()


def decrypt_value(encrypted_value: str) -> str:
    return _fernet.decrypt(encrypted_value.encode()).decode()
