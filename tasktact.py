#!/usr/bin/env python3
# TaskTact – Intelligent To-Do Manager
# Console-based application

import json
import os
import datetime
import uuid
from typing import List, Dict, Optional

DATA_FILE = "tasktact_data.json"

def now_iso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")

def read_json_file(path: str) -> Dict:
    if not os.path.exists(path):
        return {"tasks": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json_file(path: str, data: Dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def generate_id() -> str:
    return str(uuid.uuid4())[:8]

def create_task(title: str, description: str = "", category: str = "General",
                due_date: Optional[str] = None, priority: str = "Medium") -> Dict:
    return {
        "id": generate_id(),
        "title": title.strip(),
        "description": description.strip(),
        "category": category.strip() if category else "General",
        "due_date": due_date.strip() if due_date else None,
        "priority": priority.capitalize(),
        "status": "Pending",
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }

def find_task_by_id(tasks: List[Dict], task_id: str) -> Optional[Dict]:
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None

def load_data() -> List[Dict]:
    data = read_json_file(DATA_FILE)
    return data.get("tasks", [])

def save_data(tasks: List[Dict]) -> None:
    write_json_file(DATA_FILE, {"tasks": tasks})

def add_task(tasks: List[Dict]) -> None:
    title = input("Title: ").strip()
    if not title:
        print("Title can't be empty.")
        return
    description = input("Description (optional): ").strip()
    category = input("Category (default 'General'): ").strip() or "General"
    due_date = input("Due date (YYYY-MM-DD) (optional): ").strip() or None
    priority = input("Priority (Low/Medium/High) [Medium]: ").strip().capitalize() or "Medium"
    task = create_task(title, description, category, due_date, priority)
    tasks.append(task)
    save_data(tasks)
    print(f"Task added with id: {task['id']}")

def update_task(tasks: List[Dict]) -> None:
    tid = input("Enter task id to update: ").strip()
    task = find_task_by_id(tasks, tid)
    if not task:
        print("Task not found.")
        return
    print("Press Enter to keep current value.")
    new_title = input(f"Title [{task['title']}]: ").strip()
    new_desc = input(f"Description [{task['description']}]: ").strip()
    new_cat = input(f"Category [{task['category']}]: ").strip()
    new_due = input(f"Due date [{task['due_date']}]: ").strip()
    new_pri = input(f"Priority [{task['priority']}]: ").strip()
    if new_title: task["title"] = new_title
    if new_desc: task["description"] = new_desc
    if new_cat: task["category"] = new_cat
    if new_due: task["due_date"] = new_due
    if new_pri: task["priority"] = new_pri.capitalize()
    task["updated_at"] = now_iso()
    save_data(tasks)
    print("Task updated.")

def delete_task(tasks: List[Dict]) -> None:
    tid = input("Enter task id to delete: ").strip()
    task = find_task_by_id(tasks, tid)
    if not task:
        print("Task not found.")
        return
    confirm = input(f"Delete task '{task['title']}'? (y/N): ").strip().lower()
    if confirm == "y":
        tasks.remove(task)
        save_data(tasks)
        print("Task deleted.")
    else:
        print("Delete cancelled.")

def mark_done(tasks: List[Dict], done: bool = True) -> None:
    tid = input("Enter task id: ").strip()
    task = find_task_by_id(tasks, tid)
    if not task:
        print("Task not found.")
        return
    task["status"] = "Done" if done else "Pending"
    task["updated_at"] = now_iso()
    save_data(tasks)
    print(f"Task marked as {'Done' if done else 'Pending'}.")

def list_tasks(tasks: List[Dict], category: Optional[str] = None,
               status: Optional[str] = None, search: Optional[str] = None) -> None:
    filtered = tasks[:]
    if category:
        filtered = [t for t in filtered if t["category"].lower() == category.lower()]
    if status:
        filtered = [t for t in filtered if t["status"].lower() == status.lower()]
    if search:
        s = search.lower()
        filtered = [t for t in filtered if s in t["title"].lower() or s in t["description"].lower()]
    if not filtered:
        print("No tasks found.")
        return
    print("="*60)
    for t in filtered:
        print(f"[{t['id']}] {t['title']} | {t['category']} | {t['priority']} | {t['status']}")
    print("="*60)

def summary(tasks: List[Dict]) -> None:
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "Done")
    pending = total - done
    print(f"Total: {total}, Done: {done}, Pending: {pending}")

def export_to_txt(tasks: List[Dict], path: str = "tasktact_export.txt") -> None:
    with open(path, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(f"ID: {t['id']}, Title: {t['title']}, Status: {t['status']}\n")
    print(f"Exported {len(tasks)} tasks to {path}")

def print_menu() -> None:
    print("\nTaskTact – Intelligent To-Do Manager")
    print("1. Add task")
    print("2. Update task")
    print("3. Delete task")
    print("4. Mark task as Done")
    print("5. Mark task as Pending")
    print("6. List tasks")
    print("7. Summary")
    print("8. Export to TXT")
    print("9. Save & Exit")
    print("0. Exit without saving")

def cli_loop():
    tasks = load_data()
    while True:
        print_menu()
        choice = input("Choose: ").strip()
        if choice == "1": add_task(tasks)
        elif choice == "2": update_task(tasks)
        elif choice == "3": delete_task(tasks)
        elif choice == "4": mark_done(tasks, True)
        elif choice == "5": mark_done(tasks, False)
        elif choice == "6": list_tasks(tasks)
        elif choice == "7": summary(tasks)
        elif choice == "8": export_to_txt(tasks)
        elif choice == "9":
            save_data(tasks)
            print("Data saved. Bye!")
            break
        elif choice == "0":
            print("Exiting without saving.")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    cli_loop()
