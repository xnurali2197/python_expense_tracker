import sqlite3
import time
from functools import wraps
import datetime

def timer_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"[DECORATOR] {func.__name__} — {end - start:.4f} soniya")
        return result
    return wrapper

class ExpenseTracker:
    def __init__(self, user_name="Foydalanuvchi"):
        self._user_name = user_name
        self._create_db()

    @property
    def user_name(self):
        return self._user_name

    @user_name.setter
    def user_name(self, value):
        if len(value.strip()) < 2:
            raise ValueError("Ism kamida 2 harfdan iborat bo'lishi kerak!")
        self._user_name = value
        print(f"Foydalanuvchi nomi yangilandi: {value}")

    def _create_db(self):
        conn = sqlite3.connect("expenses.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY,
            date TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )''')
        conn.commit()
        conn.close()

    @timer_decorator
    def add_expense(self, category, amount, description):
        if amount <= 0:
            print("Summa musbat bo'lishi kerak!")
            return
        conn = sqlite3.connect("expenses.db")
        cursor = conn.cursor()
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor.execute("INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
                       (now, category, amount, description))
        conn.commit()
        conn.close()
        print(f"✅ Xarajat qo'shildi: {category} — {amount} so'm")

    @timer_decorator
    def show_all_expenses(self):
        conn = sqlite3.connect("expenses.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = cursor.fetchall()
        conn.close()
        print(f"\n=== {self.user_name} ning Xarajatlari ===")
        if not rows:
            print("Hozircha xarajatlar yo'q.")
            return
        total = 0
        for r in rows:
            print(f"{r[1]} | {r[2]:<15} | {r[3]:>8} so'm | {r[4]}")
            total += r[3]
        print(f"\nJami xarajat: {total:.2f} so'm")

    @timer_decorator
    def monthly_summary(self):
        conn = sqlite3.connect("expenses.db")
        cursor = conn.cursor()
        cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
        summary = cursor.fetchall()
        conn.close()
        print(f"\n=== {self.user_name} — Oylik hisobot ===")
        if not summary:
            print("Ma'lumot yo'q.")
            return
        for cat, suma in summary:
            print(f"{cat:<15} : {suma:>8.2f} so'm")

    def info(self):
        print(f"\n💰 Xarajat kuzatuvchisi — {self.user_name}")

if __name__ == "__main__":
    tracker = ExpenseTracker()
    print("=== Xarajatlar Kuzatuvchisi ===")
    while True:
        print("\n1. Xarajat qo'shish\n2. Barcha xarajatlarni ko'rish\n3. Oylik hisobot\n4. Foydalanuvchi nomini o'zgartirish\n5. Chiqish")
        choice = input("Tanlang (1-5): ").strip()
        if choice == "1":
            cat = input("Kategoriya (masalan: Ovqat, Transport): ").strip()
            try:
                amt = float(input("Summa (so'm): "))
                desc = input("Tavsif: ").strip()
                tracker.add_expense(cat, amt, desc)
            except ValueError:
                print("Noto'g'ri summa!")
        elif choice == "2":
            tracker.show_all_expenses()
        elif choice == "3":
            tracker.monthly_summary()
        elif choice == "4":
            new_name = input("Yangi ism: ").strip()
            try:
                tracker.user_name = new_name
            except ValueError as e:
                print(e)
        elif choice == "5":
            print("Dastur tugadi!")
            break
        else:
            print("Noto'g'ri tanlov!")
