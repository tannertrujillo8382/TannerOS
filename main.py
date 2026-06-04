from datetime import datetime
import tkinter as tk
import json
import os
import webbrowser
from PIL import Image, ImageTk
import feedparser
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_FILE = os.path.join(BASE_DIR, "tasks.json")

# ---------------- COLORS ----------------
RED = "#e53935"
BLUE = "#1e88e5"
GREEN = "#4ade80"
YELLOW = "#fbbf24"
TEXT = "#e5e7eb"

CARD = "#111827"
SIDEBAR = "#0b1220"

# ---------------- TASK STORAGE ----------------
def load_tasks():
    if os.path.exists(TASK_FILE):
        try:
            with open(TASK_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_tasks(tasks):
    with open(TASK_FILE, "w") as f:
        json.dump(tasks, f)

# ---------------- WEATHER ----------------
def get_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=32.6859&longitude=-117.1831&current=temperature_2m,weather_code&temperature_unit=fahrenheit"
        data = json.loads(urllib.request.urlopen(url, timeout=5).read().decode())

        temp = data["current"]["temperature_2m"]
        code = data["current"]["weather_code"]

        if code == 0:
            cond = "☀️ Clear"
        elif code in [1,2,3]:
            cond = "⛅ Cloudy"
        elif code in [45,48]:
            cond = "🌫 Fog"
        elif code in [51,61,63,65]:
            cond = "🌧 Rain"
        else:
            cond = "🌍 Mixed"

        return f"{cond} — {temp}°F San Diego"
    except:
        return "Weather unavailable"

def open_link(url):
    webbrowser.open(url)

# ---------------- APP ----------------
class TannerOS:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Tanner OS")
        self.window.geometry("1200x700")
        self.window.minsize(1000, 600)
        self.window.resizable(True, True)

        self.fullscreen = False
        self.window.bind("<F11>", self.toggle_fullscreen)
        self.window.bind("<Escape>", self.exit_fullscreen)

        # ---------------- BACKGROUND (DYNAMIC RESIZE FIX) ----------------
        img_path = os.path.join(BASE_DIR, "spiderman.jpg")
        self.original_bg = Image.open(img_path)

        self.bg_label = tk.Label(self.window)
        self.bg_label.place(relwidth=1, relheight=1)
        self.bg_label.lower()

        self.window.bind("<Configure>", self.resize_background)

        # STATE
        self.tasks = load_tasks()
        self.news_open = True

        # ---------------- NEWS ----------------
        self.toggle_btn = tk.Button(self.window, text="Hide News", bg=RED, fg="white",
                                     command=self.toggle_news)
        self.toggle_btn.place(x=10, y=10)

        self.news_panel = tk.Frame(self.window, bg=SIDEBAR)
        self.news_panel.place(relx=0.01, rely=0.08, relwidth=0.32, relheight=0.88)

        self.news_box = tk.Frame(self.news_panel, bg=SIDEBAR)
        self.news_box.pack(fill="both", expand=True)

        # ---------------- MAIN ----------------
        self.panel = tk.Frame(self.window, bg=CARD)
        self.panel.place(relx=0.35, rely=0.08, relwidth=0.33, relheight=0.88)

        tk.Label(self.panel, text="🕷 Tanner OS", bg=CARD, fg=RED,
                 font=("Arial", 22, "bold")).pack()

        self.weather_label = tk.Label(self.panel, bg=CARD, fg=BLUE)
        self.weather_label.pack()
        self.update_weather()

        tk.Label(self.panel, text="🚨 Crime (San Diego)", bg=CARD, fg=RED).pack()

        self.crime_box = tk.Frame(self.panel, bg=CARD)
        self.crime_box.pack(fill="x")

        # ---------------- TASKS ----------------
        self.task_entry = tk.Entry(self.panel, bg="#1f2937", fg=TEXT)
        self.task_entry.pack(fill="x", pady=5)

        tk.Button(self.panel, text="Add Task", bg=BLUE, fg="white",
                  command=self.add_task).pack(fill="x")

        self.task_frame = tk.Frame(self.panel, bg=CARD)
        self.task_frame.pack(fill="both", expand=True)

        self.render_tasks()

        # ---------------- LINKS ----------------
        self.links_panel = tk.Frame(self.window, bg=CARD)
        self.links_panel.place(relx=0.70, rely=0.08, relwidth=0.29, relheight=0.88)

        self.make_link("School", "https://sdmiramar.edu/", RED)
        self.make_link("Canvas", "https://sdccd.instructure.com/", BLUE)
        self.make_link("YouTube", "https://youtube.com", RED)
        self.make_link("Indeed", "https://indeed.com", BLUE)
        self.make_link("Music", "https://music.youtube.com/", RED)

        self.refresh_all()
        self.window.mainloop()

    # ---------------- BACKGROUND RESIZE FIX ----------------
    def resize_background(self, event):
        try:
            w = self.window.winfo_width()
            h = self.window.winfo_height()

            img = self.original_bg.resize((w, h))
            self.bg_photo = ImageTk.PhotoImage(img)

            self.bg_label.config(image=self.bg_photo)
        except:
            pass

    # ---------------- FULLSCREEN ----------------
    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.window.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        self.fullscreen = False
        self.window.attributes("-fullscreen", False)

    # ---------------- LINKS ----------------
    def make_link(self, text, url, color):
        tk.Button(self.links_panel, text=text, bg=color, fg="white",
                  command=lambda u=url: open_link(u)).pack(fill="x", pady=5)

    # ---------------- NEWS ----------------
    def refresh_news(self):
        for w in self.news_box.winfo_children():
            w.destroy()

        feeds = {
            "BREAKING 🔴": "https://rss.cnn.com/rss/cnn_topstories.rss",
            "POLITICS 🔵": "https://www.npr.org/rss/rss.php?id=1001",
            "WHOLSEOME 💛": "https://www.goodnewsnetwork.org/feed/",
            "DISCOVERY 🧠": "https://www.sciencedaily.com/rss/all.xml"
        }

        for label, url in feeds.items():
            tk.Label(self.news_box, text=label, bg=SIDEBAR, fg=YELLOW,
                     font=("Arial", 10, "bold")).pack(anchor="w")

            feed = feedparser.parse(url)

            for e in feed.entries[:5]:
                row = tk.Frame(self.news_box, bg=SIDEBAR)
                row.pack(fill="x", pady=2)

                tk.Label(row, text=e.title[:70], bg=SIDEBAR, fg=TEXT,
                         wraplength=220).pack(side="left", fill="x", expand=True)

                tk.Button(row, text="Open", bg=BLUE, fg="white",
                          command=lambda u=e.link: open_link(u)).pack(side="right")

    # ---------------- CRIME ----------------
    def refresh_crime(self):
        for w in self.crime_box.winfo_children():
            w.destroy()

        feed = feedparser.parse(
            "https://news.google.com/rss/search?q=san+diego+crime&hl=en-US&gl=US&ceid=US:en"
        )

        for e in feed.entries[:5]:
            row = tk.Frame(self.crime_box, bg=CARD)
            row.pack(fill="x", pady=2)

            tk.Label(row, text=e.title[:70], bg=CARD, fg=TEXT,
                     wraplength=220).pack(side="left", fill="x", expand=True)

            tk.Button(row, text="Open", bg=RED, fg="white",
                      command=lambda u=e.link: open_link(u)).pack(side="right")

    # ---------------- WEATHER ----------------
    def update_weather(self):
        self.weather_label.config(text=get_weather())

    # ---------------- TASKS ----------------
    def add_task(self):
        t = self.task_entry.get().strip()
        if t:
            self.tasks.append({"text": t, "done": False})
            self.task_entry.delete(0, tk.END)
            save_tasks(self.tasks)
            self.render_tasks()

    def render_tasks(self):
        for w in self.task_frame.winfo_children():
            w.destroy()

        for i, task in enumerate(self.tasks):
            row = tk.Frame(self.task_frame, bg=CARD)
            row.pack(fill="x", pady=2)

            tk.Button(row, text="✔" if task["done"] else "⬜",
                      bg=CARD, fg=GREEN, bd=0,
                      command=lambda i=i: self.toggle_task(i)).pack(side="left")

            tk.Label(row, text=task["text"], bg=CARD, fg=TEXT).pack(side="left", fill="x", expand=True)

            tk.Button(row, text="🗑", bg=CARD, fg=RED, bd=0,
                      command=lambda i=i: self.delete_task(i)).pack(side="right")

    def toggle_task(self, i):
        self.tasks[i]["done"] = not self.tasks[i]["done"]
        save_tasks(self.tasks)
        self.render_tasks()

    def delete_task(self, i):
        del self.tasks[i]
        save_tasks(self.tasks)
        self.render_tasks()

    # ---------------- LOOP ----------------
    def refresh_all(self):
        self.refresh_news()
        self.refresh_crime()
        self.update_weather()
        self.window.after(600000, self.refresh_all)

    # ---------------- TOGGLE NEWS ----------------
    def toggle_news(self):
        if self.news_open:
            self.news_panel.place_forget()
        else:
            self.news_panel.place(relx=0.01, rely=0.08, relwidth=0.32, relheight=0.88)
        self.news_open = not self.news_open


# ---------------- RUN ----------------
TannerOS()