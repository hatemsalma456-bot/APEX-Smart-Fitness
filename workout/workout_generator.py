# تحديد التقسيمة.
# تخزين مكتبة التمارين.
# إنشاء Workout Plan.

# ==========================================
#ربط الداتا بيز بالفولدر دا 
# ==========================================

from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from Database.database import get_all_exercises

# ==========================================
# Section: Connect Exercises with Database IDs
# ربط أسماء التمارين بالـ IDs الموجودة في الداتابيز
# ==========================================

def get_exercise_id_map():
    database_exercise = get_all_exercises()

    exercise_id_map = {
        exercise["exercise_name"]: exercise["exercise_id"]
        for exercise in database_exercise
    }

    return exercise_id_map


# ==========================================
# Section : Workout Split Logic
# تحديد تقسيمة التمرين حسب عدد الأيام
# ==========================================

def get_workout_split(days):

    if days == 1:
        return ["Full Body"]

    elif days == 2:
        return ["Upper", "Lower"]

    elif days == 3:
        return ["Push", "Pull", "Legs"]

    elif days == 4:
        return ["Upper", "Lower", "Upper", "Lower"]

    elif days == 5:
        return ["Push", "Pull", "Legs", "Upper", "Lower"]

    elif days == 6:
        return ["Push", "Pull", "Legs", "Push", "Pull", "Legs"]

    else:
        return "Invalid number of days"


# ==========================================
# Section 2: Exercise Library
# تخزين التمارين وبيانات كل تمرين
# ==========================================

workout_library = {

    "Push": [
        {
            "name": "Bench Press",
            "muscle": "Chest",
            "sets": 2,
            "reps": 10 
        },
        {
            "name": "Shoulder Press",
            "muscle": "Shoulders",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Triceps Pushdown",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        }
    ],

    "Pull": [
        {
            "name": "Lat Pulldown",
            "muscle": "Back",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Seated Cable Row",
            "muscle": "Back",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Biceps Curl",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Hammer Curl",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        }
    ],

    "Legs": [
        {
            "name": "Squat",
            "muscle": "Legs",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Leg Press",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Leg Curl",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Hip Thrust",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Calf Raises",
            "muscle": "Legs",
            "sets": 2,
            "reps":  15
        }
    ],

    "Upper": [
        {
            "name": "Chest Press",
            "muscle": "Chest",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Lat Pulldown",
            "muscle": "Back",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Lateral Raises",
            "muscle": "Shoulders",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Biceps Curl",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Triceps Extension",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        }
    ],

    "Lower": [
        {
            "name": "Squat",
            "muscle": "Legs",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Romanian Deadlift",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Hip Thrust",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Leg Extension",
            "muscle": "Legs",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Calf Raises",
            "muscle": "Legs",
            "sets": 2,
            "reps":  15
        }
    ],

    "Full Body": [
        {
            "name": "Bench Press",
            "muscle": "Chest",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Lat Pulldown",
            "muscle": "Back",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Shoulder Press",
            "muscle": "Shoulders",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Squat",
            "muscle": "Legs",
            "sets": 2,
            "reps": 10
        },
        {
            "name": "Biceps Curl",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        },
        {
            "name": "Triceps Pushdown",
            "muscle": "Arms",
            "sets": 2,
            "reps": 12
        }
    ]
}

# ==========================================
# Section: Validate Exercise IDs
# التحقق من وجود جميع تمارين الـ Workout Library في الداتابيز
# ==========================================

def validate_exercise_ids():
    exercise_id_map = get_exercise_id_map()

    missing_exercises = []

    for exercises in workout_library.values():
        for exercise in exercises:
            if exercise["name"] not in exercise_id_map:
                missing_exercises.append(exercise["name"])

    return missing_exercises


# ==========================================
# Section: Add Exercise IDs
# إضافة Database ID لكل تمرين في الـ Workout Plan
# ==========================================

def add_exercise_ids(exercises):
    exercise_id_map = get_exercise_id_map()

    updated_exercises = []

    for exercise in exercises:
        updated_exercise = exercise.copy()

        updated_exercise["exercise_id"] = exercise_id_map.get(exercise["name"])

        updated_exercises.append(updated_exercise)

    return updated_exercises


# ==========================================
# Section : Get Exercises Function
# استرجاع التمارين المناسبة لكل Workout Split
# ==========================================

def get_exercises(split_name):
        if split_name in workout_library:
            return workout_library[split_name]
        else:
            return "Invalid workout split"


# ==========================================
# Section : Generate Workout Plan
# إنشاء خطة التمرين كاملة حسب عدد الأيام
# ==========================================

def generate_workout_plan(days):
    workout_plan = {}
    split = get_workout_split(days)

    if split == "Invalid number of days":
        return split

    for day_number, day in enumerate(split, start=1):
        workout_plan[f"Day {day_number}"] = add_exercise_ids(get_exercises(day))

    return workout_plan


# ==========================================
# Section : Validation & Error Handling
# التحقق من صحة عدد أيام التمرين والتعامل مع القيم غير الصحيحة
# ==========================================

def validate_days(days):
    if days in range (1, 7):
        return True
    else:
        return False


