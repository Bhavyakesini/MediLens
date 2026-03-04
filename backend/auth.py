from db import get_connection

def register_user(username, email, password):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                    (username, email, password))
        conn.commit()
        return True
    except Exception as e:
        print("Registration error:", e)
        return False
    finally:
        cur.close()
        conn.close()

def validate_user(email, password):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT username, email FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        if user:
            return {"username": user[0], "email": user[1]}
        return None
    except Exception as e:
        print("Validation error:", e)
        return None
    finally:
        cur.close()
        conn.close()
