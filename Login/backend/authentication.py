"""
backend/authentication.py
-------------------------
ملف الباك اند (Backend Layer) الخاص بتسجيل الدخول وإنشاء الحسابات والأمان.
متوافق 100% مع ملف Database/database.py بتاع Member 5 من غير أي تعارض.
"""

import hashlib
import hmac
import os
import sys
from typing import Optional, Tuple, Dict, Any

# السطر ده بيخلي بايثون يشوف الفولدر الرئيسي للمشروع عشان نستورد من فولدر Database
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Database.database import (
    create_tables,
    add_user,
    get_user_by_username,
    get_user_count,
)


def hash_password(password: str) -> str:
    """
    بتشفر الباسورد قبل حفظه في الداتابيز عشان ممنوع يتحفظ كنص عادي (Plain Text).
    """
    # بنعمل 16 بايت عشوائيين (Salt) يتضافوا للباسورد عشان التشفير يبقى آمن ومختلف لكل مستخدم
    salt = os.urandom(16)
    # تشفير الباسورد بخوارزمية PBKDF2-HMAC-SHA256
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100_000,
    )
    # بنرجع الـ salt مع الباسورد المشفر مفصولين بنقطتين (:)
    return f"{salt.hex()}:{password_hash.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """بتتأكد وقت تسجيل الدخول هل الباسورد اللي كتبه المستخدم صح ولا غلط."""
    try:
        # بنفصل الـ salt عن الباسورد المشفر المتخزن في الداتابيز
        salt_hex, hash_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False

    # بنشفر الباسورد اللي اليوزر كتبه دلوقتي بنفس الـ salt القديم
    computed_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100_000,
    )
    # بنقارن النتيجتين بأمان؛ لو طلعوا زي بعض يبقى الباسورد صح وترجع True
    return hmac.compare_digest(computed_hash, expected_hash)


def init_auth_db() -> None:
    """
    بتنادي create_tables() من Database/database.py وتضيف حسابات تجريبية لو الجدول فاضي.
    """
    create_tables()

    if get_user_count() == 0:
        sample_users = [
            ("user1", "Demo User", hash_password("User@123"), "user"),
            ("admin", "System Admin", hash_password("Admin@123"), "admin"),
            ("ahmed_fit", "Ahmed Ali", hash_password("Ahmed@123"), "user"),
            ("sara_gym", "Sara Mohamed", hash_password("Sara@123"), "user"),
            ("omar_train", "Omar Hassan", hash_password("Omar@123"), "user"),
        ]
        for username, name, pwd_hash, role in sample_users:
            add_user(username, name, pwd_hash, role)


def validate_registration_input(
    username: str,
    name: str,
    password: str,
    confirm_password: str,
    role: str,
) -> Optional[str]:
    """
    مصفاة بتراجع بيانات التسجيل قبل ما تدخل الداتابيز (Data Validation).
    لو في غلط بترجع رسالة توضيحية، ولو كله تمام بترجع None.
    """
    # التأكد إن مفيش أي خانة فاضية (مسموح بأي طول أو مسافات في الاسم واليوزر)
    if (
        not username
        or not username.strip()
        or not name
        or not name.strip()
        or not password
        or not confirm_password
    ):
        return "All fields are required."

    # التأكد إن الباسورد 6 حروف أو أكتر
    if len(password) < 6:
        return "Password must be at least 6 characters long."

    # التأكد إن الباسورد وتأكيد الباسورد زي بعض
    if password != confirm_password:
        return "Passwords do not match."

    # التأكد إن نوع الحساب يا إما admin يا إما user
    if role not in ("admin", "user"):
        return "Invalid account role selected."

    return None


def register_user(
    username: str,
    name: str,
    password: str,
    confirm_password: str,
    role: str = "user",
) -> Tuple[bool, str]:
    """
    دالة إنشاء حساب جديد وحفظه في Database/apex.db عن طريق add_user().
    بترجع حاجتين: (نجح ولا لأ True/False، ورسالة للمستخدم).
    """
    init_auth_db()

    # الأول بنراجع البيانات، لو فيها غلطة بنوقف ونرجع رسالة الخطأ فوراً
    validation_error = validate_registration_input(
        username, name, password, confirm_password, role
    )
    if validation_error:
        return False, validation_error

    # بنشفر الباسورد قبل ما يتحفظ
    password_hash = hash_password(password)

    # بنستخدم دالة add_user() الجاهزة من ملف Member 5
    new_user_id = add_user(
        username=username.strip(),
        name=name.strip(),
        password_hash=password_hash,
        role=role,
    )

    if new_user_id is None:
        return False, "Username already exists. Please choose another."

    return True, "Account created successfully! You can now log in."


def authenticate_user(
    username: str,
    password: str,
) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    دالة تسجيل الدخول: بتدور على الحساب بالـ username عن طريق get_user_by_username()
    وتتحقق من الباسورد.
    """
    init_auth_db()

    # التأكد إن المستخدم كتب اليوزر والباسورد
    if not username or not username.strip() or not password:
        return False, None, "Please enter both username and password."

    # بنجيب بيانات المستخدم من ملف Member 5
    row = get_user_by_username(username.strip())

    # لو مفيش صف رجع يبقى الحساب مش موجود
    if row is None:
        return False, None, "Account not found. Please check your username."

    # بنختبر الباسورد اللي اتكتب مقارنة بالباسورد المشفر في الداتابيز
    if not verify_password(password, row["password_hash"]):
        return False, None, "Incorrect password. Please try again."

    # لو كله صح بنجمع بيانات المستخدم في Dictionary عشان نحفظها في session_state
    user_data = {
        "user_id": row["user_id"],
        "username": row["username"],
        "name": row["name"],
        "role": row["role"],
    }
    return True, user_data, f"Welcome back, {row['name'] or row['username']}!"