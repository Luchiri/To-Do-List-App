import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import sqlite3
from datetime import date, datetime

task_display_frame = None

# ===== DATABASE SETUP =====
conn = sqlite3.connect("tasks.db")
c = conn.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                priority TEXT,
                completed INTEGER DEFAULT 0,
                subtasks TEXT,
                category TEXT,
                tags TEXT,
                recurring TEXT
            )""")
conn.commit()

# ===== GLOBAL VARIABLES =====
selected_task = None
categories = ["Work", "Personal", "Health", "Learning", "Shopping"]

# ===== MAIN FUNCTIONS =====
def add_task():
    title = title_entry.get().strip()
    if not title:
        messagebox.showwarning("Warning", "Task title is required.")
        return

    description = desc_entry.get("1.0", tk.END).strip()
    try:
        due_date = due_entry.get_date().strftime("%Y-%m-%d")
    except Exception:
        due_date = due_entry.get()
    priority = priority_var.get()
    completed = completed_var.get()
    subtasks = subtask_entry.get("1.0", tk.END).strip()
    category = category_var.get()
    tags = tags_entry.get().strip()
    recurring = recurring_var.get()

    conn_local = sqlite3.connect("tasks.db")
    cur = conn_local.cursor()
    cur.execute("""INSERT INTO tasks (title, description, due_date, priority, completed, subtasks, 
                 category, tags, recurring)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (title, description, due_date, priority, completed, subtasks, 
               category, tags, recurring))
    conn_local.commit()
    conn_local.close()

    clear_form()
    refresh_task_list()
    messagebox.showinfo("Success", f"Task '{title}' added!")

def delete_task(task_id):
    result = messagebox.askyesno("Delete Task", "Are you sure you want to delete this task?")
    if result:
        conn_local = sqlite3.connect("tasks.db")
        cur = conn_local.cursor()
        cur.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn_local.commit()
        conn_local.close()
        refresh_task_list()
        messagebox.showinfo("Deleted", "Task deleted successfully!")

def update_task():
    global selected_task
    if not selected_task:
        messagebox.showinfo("Info", "Please select a task to edit first (click EDIT button).")
        return
    title = title_entry.get().strip()
    if not title:
        messagebox.showwarning("Warning", "Task title is required.")
        return

    description = desc_entry.get("1.0", tk.END).strip()
    try:
        due_date = due_entry.get_date().strftime("%Y-%m-%d")
    except Exception:
        due_date = due_entry.get()
    priority = priority_var.get()
    completed = completed_var.get()
    subtasks = subtask_entry.get("1.0", tk.END).strip()
    category = category_var.get()
    tags = tags_entry.get().strip()
    recurring = recurring_var.get()

    conn_local = sqlite3.connect("tasks.db")
    cur = conn_local.cursor()
    cur.execute("""UPDATE tasks SET title=?, description=?, due_date=?, priority=?, completed=?, 
                 subtasks=?, category=?, tags=?, recurring=? WHERE id=?""",
              (title, description, due_date, priority, completed, subtasks, 
               category, tags, recurring, selected_task))
    conn_local.commit()
    conn_local.close()

    clear_form()
    refresh_task_list()
    messagebox.showinfo("Success", "Task updated!")

def mark_complete(task_id):
    conn_local = sqlite3.connect("tasks.db")
    cur = conn_local.cursor()
    cur.execute("SELECT completed FROM tasks WHERE id=?", (task_id,))
    row = cur.fetchone()
    if row is None:
        conn_local.close()
        return
    new_status = 1 if row[0] == 0 else 0
    cur.execute("UPDATE tasks SET completed=? WHERE id=?", (new_status, task_id))
    conn_local.commit()
    conn_local.close()
    refresh_task_list()

def edit_task(task_id):
    global selected_task
    selected_task = task_id

    conn_local = sqlite3.connect("tasks.db")
    cur = conn_local.cursor()
    cur.execute("SELECT * FROM tasks WHERE id=?", (task_id,))
    task = cur.fetchone()
    conn_local.close()

    if task:
        title_entry.delete(0, tk.END)
        title_entry.insert(0, task[1])
        desc_entry.delete("1.0", tk.END)
        desc_entry.insert("1.0", task[2] if task[2] else "")

        if task[3]:
            try:
                due_entry.set_date(datetime.strptime(task[3], '%Y-%m-%d').date())
            except:
                due_entry.set_date(date.today())

        priority_var.set(task[4])
        completed_var.set(task[5])
        subtask_entry.delete("1.0", tk.END)
        subtask_entry.insert("1.0", task[6] if task[6] else "")

        category_var.set(task[7] if task[7] else "Work")
        tags_entry.delete(0, tk.END)
        tags_entry.insert(0, task[8] if task[8] else "")
        recurring_var.set(task[9] if task[9] else "None")

        status_label.config(text=f"EDITING: {task[1]}", fg="red")

def clear_form():
    global selected_task
    selected_task = None
    title_entry.delete(0, tk.END)
    desc_entry.delete("1.0", tk.END)
    due_entry.set_date(date.today())
    priority_var.set("Low")
    completed_var.set(0)
    subtask_entry.delete("1.0", tk.END)
    category_var.set("Work")
    tags_entry.delete(0, tk.END)
    recurring_var.set("None")
    status_label.config(text="Ready to add new task", fg="green")

def refresh_task_list():
    global task_display_frame

    for widget in task_display_frame.winfo_children():
        widget.destroy()

    conn_local = sqlite3.connect("tasks.db")
    cur = conn_local.cursor()
    cur.execute("SELECT * FROM tasks ORDER BY completed ASC, id DESC")
    tasks = cur.fetchall()
    conn_local.close()

    if not tasks:
        no_tasks = tk.Label(task_display_frame, 
                           text="📝 No tasks yet!\n\nAdd your first task using the form above.", 
                           font=("Arial", 18, "bold"), 
                           fg="#666666", 
                           bg="#ffffff",
                           justify=tk.CENTER,
                           pady=50)
        no_tasks.pack(expand=True)
        return

    title_label = tk.Label(task_display_frame, 
                          text=f"📋 Your Tasks ({len(tasks)} total)",
                          font=("Arial", 20, "bold"),
                          bg="#ffffff",
                          fg="#333333")
    title_label.pack(pady=10)

    for i, task in enumerate(tasks, 1):
        task_id = task[0]
        title = task[1]
        desc = task[2] or ""
        due_date = task[3] or ""
        priority = task[4]
        completed = task[5]
        subtasks = task[6] or ""
        category = task[7] or ""
        tags = task[8] or ""
        recurring = task[9] or ""

        if completed:
            task_bg = "#f8f9fa"
            title_color = "#6c757d"
            title_font = ("Arial", 16, "overstrike")
        else:
            task_bg = "#ffffff"
            title_color = "#212529"
            title_font = ("Arial", 16, "bold")

        task_frame = tk.Frame(task_display_frame, bg=task_bg, relief="solid", bd=2, padx=20, pady=15)
        task_frame.pack(fill="x", pady=5)

        header_frame = tk.Frame(task_frame, bg=task_bg)
        header_frame.pack(fill="x")

        task_title = tk.Label(header_frame,
                             text=f"{i}. {title}",
                             font=title_font,
                             fg=title_color,
                             bg=task_bg,
                             anchor="w")
        task_title.pack(side="left", fill="x", expand=True)

        priority_colors = {"Low": "#28a745", "Medium": "#ffc107", "High": "#dc3545"}
        priority_color = priority_colors.get(priority, "#6c757d")
        priority_badge = tk.Label(header_frame,
                                 text=priority.upper(),
                                 bg=priority_color,
                                 fg="white",
                                 font=("Arial", 12, "bold"),
                                 padx=10,
                                 pady=3)
        priority_badge.pack(side="right")

        details_frame = tk.Frame(task_frame, bg=task_bg)
        details_frame.pack(fill="x", pady=(5, 0))

        if desc:
            desc_label = tk.Label(details_frame,
                                 text=f"Description: {desc}",
                                 font=("Arial", 12),
                                 fg="#495057",
                                 bg=task_bg,
                                 anchor="w",
                                 wraplength=600,
                                 justify="left")
            desc_label.pack(fill="x")

        info_parts = []
        if due_date:
            info_parts.append(f"Due: {due_date}")
        if category:
            info_parts.append(f"Category: {category}")
        if tags:
            info_parts.append(f"Tags: {tags}")
        if recurring and recurring != "None":
            info_parts.append(f"Repeats: {recurring}")

        if info_parts:
            info_label = tk.Label(details_frame,
                                 text=" | ".join(info_parts),
                                 font=("Arial", 11),
                                 fg="#6c757d",
                                 bg=task_bg,
                                 anchor="w")
            info_label.pack(fill="x")

        if subtasks.strip():
            subtasks_frame = tk.Frame(task_frame, bg=task_bg)
            subtasks_frame.pack(fill="x", pady=(5, 0))

            sub_title = tk.Label(subtasks_frame,
                               text="Subtasks:",
                               font=("Arial", 12, "bold"),
                               fg="#495057",
                               bg=task_bg,
                               anchor="w")
            sub_title.pack(fill="x")

            for line in subtasks.strip().split('\n'):
                if line.strip():
                    sub_label = tk.Label(subtasks_frame,
                                        text=f"  • {line.strip()}",
                                        font=("Arial", 11),
                                        fg="#6c757d",
                                        bg=task_bg,
                                        anchor="w")
                    sub_label.pack(fill="x")

        buttons_frame = tk.Frame(task_frame, bg=task_bg)
        buttons_frame.pack(fill="x", pady=(10, 0))

        id_label = tk.Label(buttons_frame,
                           text=f"Task ID: {task_id}",
                           font=("Arial", 10),
                           fg="#adb5bd",
                           bg=task_bg)
        id_label.pack(side="left")

        if completed:
            status_btn = tk.Button(buttons_frame,
                                  text="↻ REOPEN",
                                  bg="#ffc107",
                                  fg="white",
                                  font=("Arial", 11, "bold"),
                                  padx=15,
                                  pady=5,
                                  command=lambda tid=task_id: mark_complete(tid))
            status_btn.pack(side="right", padx=2)
        else:
            status_btn = tk.Button(buttons_frame,
                                  text="✓ COMPLETE",
                                  bg="#28a745",
                                  fg="white",
                                  font=("Arial", 11, "bold"),
                                  padx=15,
                                  pady=5,
                                  command=lambda tid=task_id: mark_complete(tid))
            status_btn.pack(side="right", padx=2)

        edit_btn = tk.Button(buttons_frame,
                            text="✎ EDIT",
                            bg="#007bff",
                            fg="white",
                            font=("Arial", 11, "bold"),
                            padx=15,
                            pady=5,
                            command=lambda tid=task_id: edit_task(tid))
        edit_btn.pack(side="right", padx=2)

        delete_btn = tk.Button(buttons_frame,
                              text="✗ DELETE",
                              bg="#dc3545",
                              fg="white",
                              font=("Arial", 11, "bold"),
                              padx=15,
                              pady=5,
                              command=lambda tid=task_id: delete_task(tid))
        delete_btn.pack(side="right", padx=2)

# ===== MAIN WINDOW =====
root = tk.Tk()
root.title("To-Do List")
root.geometry("1000x800")
root.config(bg="#f8f9fa")

header = tk.Label(root, text="📝 To-Do List", bg="#f8f9fa", fg="#212529", 
                 font=("Arial", 28, "bold"))
header.pack(pady=20)

form_frame = tk.LabelFrame(root, text=" Add/Edit Task ", font=("Arial", 14, "bold"),
                          bg="#f8f9fa", fg="#212529")
form_frame.pack(fill=tk.X, padx=20, pady=10)

form_grid = tk.Frame(form_frame, bg="#f8f9fa")
form_grid.pack(fill=tk.X, padx=20, pady=15)

tk.Label(form_grid, text="Title*:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w", pady=5)
title_entry = tk.Entry(form_grid, width=40, font=("Arial", 12))
title_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
tk.Label(form_grid, text="Priority:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=(20,5), sticky="w", pady=5)
priority_var = tk.StringVar(value="Low")
priority_dropdown = ttk.Combobox(form_grid, textvariable=priority_var, values=["Low", "Medium", "High"], state="readonly", width=12)
priority_dropdown.grid(row=0, column=3, padx=5, pady=5)

tk.Label(form_grid, text="Category:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", pady=5)
category_var = tk.StringVar(value="Work")
category_dropdown = ttk.Combobox(form_grid, textvariable=category_var, values=categories, state="readonly", width=37)
category_dropdown.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
tk.Label(form_grid, text="Due Date:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=1, column=2, padx=(20,5), sticky="w", pady=5)
due_entry = DateEntry(form_grid, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
due_entry.grid(row=1, column=3, padx=5, pady=5)

tk.Label(form_grid, text="Tags:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5)
tags_entry = tk.Entry(form_grid, width=40, font=("Arial", 12))
tags_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
tk.Label(form_grid, text="Recurring:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=2, column=2, padx=(20,5), sticky="w", pady=5)
recurring_var = tk.StringVar(value="None")
recurring_dropdown = ttk.Combobox(form_grid, textvariable=recurring_var, values=["None", "Daily", "Weekly", "Monthly"], state="readonly", width=12)
recurring_dropdown.grid(row=2, column=3, padx=5, pady=5)

tk.Label(form_grid, text="Description:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=3, column=0, sticky="nw", pady=5)
desc_entry = tk.Text(form_grid, width=60, height=3, wrap="word", font=("Arial", 11))
desc_entry.grid(row=3, column=1, columnspan=3, padx=10, pady=5, sticky="ew")

tk.Label(form_grid, text="Subtasks:", bg="#f8f9fa", font=("Arial", 12, "bold")).grid(row=4, column=0, sticky="nw", pady=5)
subtask_entry = tk.Text(form_grid, width=60, height=4, wrap="word", font=("Arial", 11))
subtask_entry.grid(row=4, column=1, columnspan=3, padx=10, pady=5, sticky="ew")

completed_var = tk.IntVar()
completed_cb = tk.Checkbutton(form_grid, text="Mark as Completed", variable=completed_var, bg="#f8f9fa", font=("Arial", 12))
completed_cb.grid(row=5, column=0, columnspan=2, sticky="w", pady=10)

form_grid.columnconfigure(1, weight=1)

button_section = tk.Frame(root, bg="#f8f9fa")
button_section.pack(pady=20)

status_label = tk.Label(button_section, text="Ready to add new task", font=("Arial", 14, "bold"), bg="#f8f9fa", fg="green")
status_label.pack(pady=10)

buttons_frame = tk.Frame(button_section, bg="#f8f9fa")
buttons_frame.pack()

add_btn = tk.Button(buttons_frame, text="➕ ADD TASK", font=("Arial", 18, "bold"), bg="#28a745", fg="white", padx=30, pady=12, command=add_task)
add_btn.pack(side=tk.LEFT, padx=10)

update_btn = tk.Button(buttons_frame, text="✎ UPDATE TASK", font=("Arial", 18, "bold"), bg="#007bff", fg="white", padx=30, pady=12, command=update_task)
update_btn.pack(side=tk.LEFT, padx=10)

clear_btn = tk.Button(buttons_frame, text="🗑 CLEAR FORM", font=("Arial", 18, "bold"), bg="#6c757d", fg="white", padx=30, pady=12, command=clear_form)
clear_btn.pack(side=tk.LEFT, padx=10)

tasks_container = tk.Frame(root, bg="#e9ecef", relief="sunken", bd=2)
tasks_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))

canvas = tk.Canvas(tasks_container, bg="#ffffff")
scrollbar = ttk.Scrollbar(tasks_container, orient="vertical", command=canvas.yview)

task_display_frame = tk.Frame(canvas, bg="#ffffff")
canvas.create_window((0, 0), window=task_display_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

def configure_scroll(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

task_display_frame.bind('<Configure>', configure_scroll)
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

def on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")

canvas.bind("<MouseWheel>", on_mousewheel)

refresh_task_list()

root.mainloop()
conn.close()
