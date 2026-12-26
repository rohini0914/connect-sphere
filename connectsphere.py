
import tkinter as tk
from tkinter import messagebox, scrolledtext
import sqlite3
import hashlib

# ---------------- Database Setup ----------------
DB_FILE = "anonymous_app.db"
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    nickname TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    comment TEXT NOT NULL,
    FOREIGN KEY(post_id) REFERENCES posts(id),
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS suggestion_posts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    title TEXT,
    content TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS suggestions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    user_id INTEGER,
    suggestion TEXT
)
""")
conn.commit()

# ---------------- Utility ----------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------------- Main App ----------------
class AnonymousApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Connect Sphere Platform")
        self.geometry("950x650")
        self.current_user = None

        self.frames = {}
        for F in (FrontPage, RegisterPage, LoginPage, OthersContentPage, SuggestionHubPage, ProfilePage):
            frame = F(parent=self, controller=self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)
        self.show_frame(FrontPage)

    def show_frame(self, page):
        frame = self.frames[page]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()

# ---------------- Front Page ----------------
class FrontPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f5")
        self.controller = controller

        sidebar = tk.Frame(self, bg="#2c3e50", width=220)
        sidebar.pack(side="left", fill="y")

        tk.Label(sidebar, text="Menu", font=("Arial", 16, "bold"), fg="white", bg="#2c3e50").pack(pady=20)
        tk.Button(sidebar, text="Register", bg="#e74c3c", fg="white", width=18,
                  font=("Arial", 12, "bold"), command=lambda: controller.show_frame(RegisterPage)).pack(pady=10)
        tk.Button(sidebar, text="Login", bg="#3498db", fg="white", width=18,
                  font=("Arial", 12, "bold"), command=lambda: controller.show_frame(LoginPage)).pack(pady=10)
        tk.Button(sidebar, text="Others Posts", bg="#3498db", fg="white", width=18,
                  font=("Arial", 12, "bold"), command=lambda: self.check_login(controller, OthersContentPage)).pack(pady=10)
        tk.Button(sidebar, text="Suggestion Hub", bg="#3498db", fg="white", width=18,
                  font=("Arial", 12, "bold"), command=lambda: self.check_login(controller, SuggestionHubPage)).pack(pady=10)
        tk.Button(sidebar, text="My Profile", bg="#3498db", fg="white", width=18,
                  font=("Arial", 12, "bold"), command=lambda: self.check_login(controller, ProfilePage)).pack(pady=10)

        # Profile emoji + nickname on top right
        self.profile_label = tk.Label(self, text="", font=("Arial", 12, "bold"), bg="#f5f5f5")
        self.profile_label.place(relx=0.85, rely=0.02)

        self.main_area = tk.Frame(self, bg="#f5f5f5")
        self.main_area.pack(side="right", fill="both", expand=True)
        self.welcome_label = tk.Label(self.main_area, text="Share your thoughts. Connect with people.",
                                      font=("Arial", 20, "bold"), bg="#f5f5f5")
        self.welcome_label.pack(pady=60)

    def check_login(self, controller, page):
        if controller.current_user:
            controller.show_frame(page)
        else:
            messagebox.showinfo("Login Required", "You must login first to access this page.")

    def refresh(self):
        if self.controller.current_user:
            cursor.execute("SELECT nickname FROM users WHERE id=?", (self.controller.current_user,))
            nickname = cursor.fetchone()[0]
            self.profile_label.config(text=f"👤 {nickname}")
            self.welcome_label.config(text=f"Welcome {nickname}!")
        else:
            self.profile_label.config(text="")
            self.welcome_label.config(text="Welcome to 🌎Connect Sphere ")

# ---------------- Register Page ----------------
class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f5")
        self.controller = controller

        tk.Label(self, text="Register", font=("Arial", 20, "bold"), bg="#f5f5f5").pack(pady=20)
        tk.Label(self, text="Username:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.username_entry = tk.Entry(self, font=("Arial", 12))
        self.username_entry.pack(pady=5)
        tk.Label(self, text="Password:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.password_entry = tk.Entry(self, font=("Arial", 12), show="*")
        self.password_entry.pack(pady=5)
        self.show_pass_var = tk.IntVar()
        tk.Checkbutton(self, text="Show Password", variable=self.show_pass_var,
                       command=self.toggle_password, bg="#f5f5f5").pack()
        tk.Label(self, text="Nickname:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.nickname_entry = tk.Entry(self, font=("Arial", 12))
        self.nickname_entry.pack(pady=5)
        tk.Button(self, text="Register", bg="#e74c3c", fg="white", font=("Arial", 14),
                  command=self.register).pack(pady=10)
        tk.Button(self, text="Back to Home", bg="#bdc3c7", fg="#2c3e50", font=("Arial", 12),
                  command=lambda: controller.show_frame(FrontPage)).pack()

    def toggle_password(self):
        self.password_entry.config(show="" if self.show_pass_var.get() else "*")

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        nickname = self.nickname_entry.get().strip()

        if not username or not password or not nickname:
            messagebox.showwarning("Input Error", "All fields must be filled.")
            return

        try:
            cursor.execute("INSERT INTO users (username, password, nickname) VALUES (?, ?, ?)",
                           (username, hash_password(password), nickname))
            conn.commit()
            messagebox.showinfo("Success", "Registered successfully! Please login.")
            self.controller.show_frame(LoginPage)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")

# ---------------- Login Page ----------------
class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f5")
        self.controller = controller

        tk.Label(self, text="Login", font=("Arial", 20, "bold"), bg="#f5f5f5").pack(pady=20)
        tk.Label(self, text="Username:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.username_entry = tk.Entry(self, font=("Arial", 12))
        self.username_entry.pack(pady=5)
        tk.Label(self, text="Password:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.password_entry = tk.Entry(self, font=("Arial", 12), show="*")
        self.password_entry.pack(pady=5)
        self.show_pass_var = tk.IntVar()
        tk.Checkbutton(self, text="Show Password", variable=self.show_pass_var,
                       command=self.toggle_password, bg="#f5f5f5").pack()
        tk.Button(self, text="Login", bg="#3498db", fg="white", font=("Arial", 14),
                  command=self.login).pack(pady=10)
        tk.Button(self, text="Back to Home", bg="#bdc3c7", fg="#2c3e50", font=("Arial", 12),
                  command=lambda: controller.show_frame(FrontPage)).pack()

    def toggle_password(self):
        self.password_entry.config(show="" if self.show_pass_var.get() else "*")

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        hashed_pw = hash_password(password)
        cursor.execute("SELECT id, password FROM users WHERE username=?", (username,))
        result = cursor.fetchone()
        if result and result[1] == hashed_pw:
            self.controller.current_user = result[0]
            messagebox.showinfo("Login Success", f"Welcome {username}!")
            self.controller.show_frame(FrontPage)
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password.")

# ---------------- Others Content Page ----------------
class OthersContentPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f5")
        self.controller = controller
        tk.Label(self, text="Others Posts", font=("Arial", 20, "bold"), bg="#f5f5f5").pack(pady=10)
        tk.Button(self, text="Back to Home", bg="#bdc3c7", fg="#2c3e50", font=("Arial", 12),
                  command=lambda: controller.show_frame(FrontPage)).pack(pady=5)

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, bg="#f5f5f5")
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.posts_frame = tk.Frame(canvas, bg="#f5f5f5")
        self.posts_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.posts_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def refresh(self):
        for widget in self.posts_frame.winfo_children():
            widget.destroy()

        cursor.execute("""
            SELECT posts.id, users.nickname, posts.title, posts.content
            FROM posts JOIN users ON posts.user_id = users.id
            WHERE posts.user_id != ? ORDER BY posts.id DESC
        """, (self.controller.current_user,))
        posts = cursor.fetchall()

        for post_id, nickname, title, content in posts:
            frame = tk.Frame(self.posts_frame, bg="white", bd=2, relief="ridge", padx=5, pady=5)
            frame.pack(fill="x", padx=10, pady=5)
            tk.Label(frame, text=f"{title} (by {nickname})", font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
            tk.Label(frame, text=content, wraplength=1300, justify="left", bg="white").pack(anchor="w", pady=2)

            comments_frame = tk.Frame(frame, bg="#f5f5f5")
            comments_frame.pack(fill="x", pady=5)

            cursor.execute("""
                SELECT users.nickname, comments.comment
                FROM comments JOIN users ON comments.user_id=users.id
                WHERE comments.post_id=? ORDER BY comments.id ASC
            """, (post_id,))
            comments = cursor.fetchall()
            for nick, comment in comments:
                tk.Label(comments_frame, text=f"{nick}: {comment}", bg="#f5f5f5",
                         anchor="w", justify="left", wraplength=1300).pack(anchor="w")

            input_frame = tk.Frame(frame, bg="white")
            input_frame.pack(fill="x", pady=5)
            entry = tk.Entry(input_frame, width=80)
            entry.pack(side="left", padx=5)
            tk.Button(input_frame, text="Comment", bg="#3498db", fg="white",
                      command=lambda e=entry, pid=post_id: self.add_comment(e, pid)).pack(side="left", padx=5)

    def add_comment(self, entry_widget, post_id):
        text = entry_widget.get().strip()
        if text:
            cursor.execute("INSERT INTO comments (post_id, user_id, comment) VALUES (?, ?, ?)",
                           (post_id, self.controller.current_user, text))
            conn.commit()
            entry_widget.delete(0, tk.END)
            self.refresh()
        else:
            messagebox.showwarning("Error", "Comment cannot be empty.")

# ---------------- Suggestion Hub Page ----------------
class SuggestionHubPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#1c1f3b")
        self.controller = controller

        tk.Label(self, text="Suggestion Hub", font=("Arial", 20, "bold"), bg="#1c1f3b", fg="white").pack(pady=10)
        tk.Button(self, text="Back to Home", bg="#bdc3c7", command=lambda: controller.show_frame(FrontPage)).pack(pady=5)

        main_frame = tk.Frame(self, bg="#1c1f3b")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Left column - other users
        left_container = tk.Frame(main_frame, bg="#1c1f3b")
        left_container.pack(side="left", fill="both", expand=True, padx=(0,5))
        tk.Label(left_container, text="Others' Questions", font=("Arial", 16, "bold"), bg="#1c1f3b", fg="white").pack(pady=5)
        self.left_posts = tk.Frame(left_container, bg="#1c1f3b")
        self.left_posts.pack(fill="both", expand=True)

        # Divider
        divider = tk.Frame(main_frame, bg="#444466", width=2)
        divider.pack(side="left", fill="y", padx=5)

        # Right column - my questions + create
        right_container = tk.Frame(main_frame, bg="#1c1f3b")
        right_container.pack(side="left", fill="both", expand=True, padx=(5,0))

        tk.Label(right_container, text="Ask Question / Situation / Idea", font=("Arial", 14, "bold"), bg="#1c1f3b", fg="white").pack(pady=5)
        self.title_entry = tk.Entry(right_container, width=45)
        self.title_entry.pack(pady=3)
        self.content_text = scrolledtext.ScrolledText(right_container, width=50, height=4)
        self.content_text.pack(pady=3)
        tk.Button(right_container, text="Post Question", bg="#e74c3c", fg="white", command=self.add_post).pack(pady=5)
        tk.Label(right_container, text="My Questions", font=("Arial", 14, "bold"), bg="#1c1f3b", fg="white").pack(pady=10)
        self.right_posts = tk.Frame(right_container, bg="#1c1f3b")
        self.right_posts.pack(fill="both", expand=True)

    def add_post(self):
        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", "end").strip()
        if title and content:
            cursor.execute("INSERT INTO suggestion_posts(user_id, title, content) VALUES (?, ?, ?)",
                           (self.controller.current_user, title, content))
            conn.commit()
            self.title_entry.delete(0, "end")
            self.content_text.delete("1.0", "end")
            self.refresh()
        else:
            messagebox.showwarning("Error", "Title and content required")

    def add_suggestion(self, entry_widget, post_id):
        text = entry_widget.get().strip()
        if text:
            cursor.execute("INSERT INTO suggestions(post_id, user_id, suggestion) VALUES (?, ?, ?)",
                           (post_id, self.controller.current_user, text))
            conn.commit()
            entry_widget.delete(0, "end")
            self.refresh()
        else:
            messagebox.showwarning("Error", "Suggestion cannot be empty")

    def refresh(self):
        for widget in self.left_posts.winfo_children():
            widget.destroy()
        for widget in self.right_posts.winfo_children():
            widget.destroy()
        cursor.execute("""
            SELECT suggestion_posts.id, suggestion_posts.user_id, users.nickname, suggestion_posts.title, suggestion_posts.content
            FROM suggestion_posts JOIN users ON suggestion_posts.user_id = users.id
            ORDER BY suggestion_posts.id DESC
        """)
        posts = cursor.fetchall()
        for post_id, user_id, nickname, title, content in posts:
            if user_id == self.controller.current_user:
                # Right side
                frame = tk.Frame(self.right_posts, bg="white", bd=2, relief="ridge", padx=5, pady=5)
                frame.pack(fill="x", pady=5)
                tk.Label(frame, text=title, font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
                tk.Label(frame, text=content, wraplength=350, justify="left", bg="white").pack(anchor="w")
                cursor.execute("SELECT users.nickname, suggestions.suggestion FROM suggestions JOIN users ON suggestions.user_id = users.id WHERE suggestions.post_id=?",(post_id,))
                suggestions = cursor.fetchall()
                for nick, suggestion in suggestions:
                    tk.Label(frame, text=f"{nick}: {suggestion}", bg="#f5f5f5", wraplength=350, justify="left").pack(anchor="w")
            else:
                # Left side
                frame = tk.Frame(self.left_posts, bg="white", bd=2, relief="ridge", padx=5, pady=5)
                frame.pack(fill="x", pady=5)
                tk.Label(frame, text=f"{title} (by {nickname})", font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
                tk.Label(frame, text=content, wraplength=350, justify="left", bg="white").pack(anchor="w")
                input_frame = tk.Frame(frame, bg="white")
                input_frame.pack(pady=5)
                entry = tk.Entry(input_frame, width=30)
                entry.pack(side="left", padx=5)
                tk.Button(input_frame, text="Suggest", bg="#e74c3c", fg="white",
                          command=lambda e=entry, pid=post_id: self.add_suggestion(e, pid)).pack(side="left")

# ---------------- Profile Page ----------------
class ProfilePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f5f5")
        self.controller = controller
        tk.Label(self, text="My Profile", font=("Arial", 20, "bold"), bg="#f5f5f5").pack(pady=10)
        top_frame = tk.Frame(self, bg="#f5f5f5")
        top_frame.pack(fill="x", pady=5)
        self.nickname_entry = tk.Entry(top_frame, font=("Arial", 12))
        self.nickname_entry.pack(side="left", padx=5)
        tk.Button(top_frame, text="Update Nickname", bg="#3498db", fg="white", font=("Arial", 12),
                  command=self.update_nickname).pack(side="left", padx=5)
        tk.Button(top_frame, text="Back to Home", bg="#bdc3c7", fg="#2c3e50", font=("Arial", 12),
                  command=lambda: controller.show_frame(FrontPage)).pack(side="right", padx=10)

        tk.Label(self, text="New Post Title:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.title_entry = tk.Entry(self, font=("Arial", 12), width=60)
        self.title_entry.pack(pady=3)
        tk.Label(self, text="Content:", font=("Arial", 12), bg="#f5f5f5").pack()
        self.content_text = scrolledtext.ScrolledText(self, width=70, height=5)
        self.content_text.pack(pady=3)
        tk.Button(self, text="Add Post", bg="#e74c3c", fg="white", font=("Arial", 12),
                  command=self.add_post).pack(pady=5)

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        canvas = tk.Canvas(container, bg="#f5f5f5")
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.posts_frame = tk.Frame(canvas, bg="#f5f5f5")
        self.posts_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=self.posts_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def update_nickname(self):
        new_nick = self.nickname_entry.get().strip()
        if new_nick:
            cursor.execute("UPDATE users SET nickname=? WHERE id=?",(new_nick, self.controller.current_user))
            conn.commit()
            messagebox.showinfo("Success", "Nickname updated!")
            self.nickname_entry.delete(0,"end")
            self.refresh()
        else:
            messagebox.showwarning("Error", "Nickname cannot be empty.")

    def add_post(self):
        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", "end").strip()
        if title and content:
            cursor.execute("INSERT INTO posts (user_id, title, content) VALUES (?, ?, ?)",
                           (self.controller.current_user, title, content))
            conn.commit()
            self.title_entry.delete(0,"end")
            self.content_text.delete("1.0","end")
            messagebox.showinfo("Success","Post added!")
            self.refresh()
        else:
            messagebox.showwarning("Error","Title and content cannot be empty.")

    def delete_post(self, post_id):
        confirm = messagebox.askyesno("Delete Post","Are you sure you want to delete this post?")
        if confirm:
            cursor.execute("DELETE FROM posts WHERE id=?",(post_id,))
            cursor.execute("DELETE FROM comments WHERE post_id=?",(post_id,))
            conn.commit()
            messagebox.showinfo("Deleted","Post deleted successfully.")
            self.refresh()

    def refresh(self):
        for widget in self.posts_frame.winfo_children():
            widget.destroy()
        cursor.execute("SELECT id, title, content FROM posts WHERE user_id=? ORDER BY id DESC",
                       (self.controller.current_user,))
        posts = cursor.fetchall()
        for post_id, title, content in posts:
            frame = tk.Frame(self.posts_frame, bg="white", bd=2, relief="ridge", padx=5, pady=5)
            frame.pack(fill="x", padx=10, pady=5)
            tk.Label(frame, text=title, font=("Arial",12,"bold"), bg="white").pack(anchor="w")
            tk.Label(frame, text=content, wraplength=1300, justify="left", bg="white").pack(anchor="w", pady=2)
            tk.Button(frame, text="Delete", bg="#e74c3c", fg="white", command=lambda pid=post_id:self.delete_post(pid)).pack(anchor="e", pady=3)

            comments_frame = tk.Frame(frame,bg="#f5f5f5")
            comments_frame.pack(fill="x", pady=5)
            cursor.execute("SELECT users.nickname, comments.comment FROM comments JOIN users ON comments.user_id=users.id WHERE comments.post_id=? ORDER BY comments.id ASC",(post_id,))
            comments = cursor.fetchall()
            for nick, comment in comments:
                tk.Label(comments_frame, text=f"{nick}: {comment}", bg="#f5f5f5",
                         anchor="w", justify="left", wraplength=1300).pack(anchor="w")

if __name__ == "__main__":
    app = AnonymousApp()
    app.mainloop()   