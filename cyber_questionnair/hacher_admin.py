import sqlite3
import hashlib
import os

try:
    from werkzeug.security import generate_password_hash  # type: ignore
except Exception:
    # Fallback implementation using PBKDF2-HMAC-SHA256
    def generate_password_hash(password: str, method: str = 'pbkdf2:sha256', salt_length: int = 16) -> str:
        salt = os.urandom(salt_length)
        dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        return salt.hex() + ':' + dk.hex()


def main():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    nouveau_hash = generate_password_hash("admin123")

    cursor.execute(
        "UPDATE admins SET password = ? WHERE username = ?",
        (nouveau_hash, "admin")
    )

    conn.commit()
    conn.close()

    print("Mot de passe haché avec succès !")
    print("Nouveau hash stocké :", nouveau_hash)


if __name__ == '__main__':
    main()