
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MAIN_DB = BASE_DIR / "Database" / "apex.db"
LOGIN_DB = BASE_DIR / "Login" / "apex.db"
PROFILE_DB = BASE_DIR / "Profile" / "apex_profile.db"


def merge_databases():
    main = sqlite3.connect(MAIN_DB)
    login = sqlite3.connect(LOGIN_DB)
    profile = sqlite3.connect(PROFILE_DB)

    try:
        main.execute("PRAGMA foreign_keys = ON")

        # 1. نقل الحسابات مع الاحتفاظ بنفس user_id
        users = login.execute("""
            SELECT user_id, username, name, password_hash, role
            FROM users
        """).fetchall()

        for user in users:
            existing = main.execute(
                "SELECT username FROM users WHERE user_id = ?",
                (user[0],)
            ).fetchone()

            if existing:
                if existing[0] != user[1]:
                    raise ValueError(
                        f"User ID conflict: {user[0]}"
                    )
                continue

            duplicate = main.execute(
                "SELECT user_id FROM users WHERE username = ?",
                (user[1],)
            ).fetchone()

            if duplicate:
                raise ValueError(
                    f"Username conflict: {user[1]}"
                )

            main.execute("""
                INSERT INTO users
                (user_id, username, name, password_hash, role)
                VALUES (?, ?, ?, ?, ?)
            """, user)

        # 2. نقل بيانات Profile
        profiles = profile.execute("""
            SELECT user_id, name, age, gender, height, weight
            FROM profiles
        """).fetchall()

        for p in profiles:
            user_id, name, age, gender, height, weight = p

            user_exists = main.execute(
                "SELECT user_id FROM users WHERE user_id = ?",
                (user_id,)
            ).fetchone()

            if not user_exists:
                raise ValueError(
                    f"Profile has no matching user: {user_id}"
                )

            main.execute("""
                UPDATE users
                SET name = COALESCE(NULLIF(name, ''), ?)
                WHERE user_id = ?
            """, (name, user_id))

            existing_profile = main.execute(
                "SELECT user_id FROM fitness_profiles WHERE user_id = ?",
                (user_id,)
            ).fetchone()

            if not existing_profile:
                main.execute("""
                    INSERT INTO fitness_profiles
                    (user_id, age, gender, height, weight)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, age, gender, height, weight))

        # 3. تحديث عداد IDs
        main.commit()

        print("MERGE COMPLETED")
        print("Users:", main.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0])
        print("Exercises:", main.execute(
            "SELECT COUNT(*) FROM exercises"
        ).fetchone()[0])
        print("Profiles:", main.execute(
            "SELECT COUNT(*) FROM fitness_profiles"
        ).fetchone()[0])

        print("\nUSER ACCOUNTS:")
        for row in main.execute(
            "SELECT user_id, username, role FROM users ORDER BY user_id"
        ):
            print(row)

        print("\nPROFILE USER IDS:")
        for row in main.execute(
            "SELECT user_id FROM fitness_profiles"
        ):
            print(row)

        print("\nINTEGRITY:")
        print(main.execute("PRAGMA integrity_check").fetchone()[0])

    except Exception:
        main.rollback()
        raise

    finally:
        profile.close()
        login.close()
        main.close()


if __name__ == "__main__":
    merge_databases()
