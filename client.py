import customtkinter as ctk
import requests
import websocket
import threading
import json
from tkinter import messagebox

# =========================
# CONFIG DINÁMICA (PRO)
# =========================

def load_config():
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except:
        return {
            "server": "http://127.0.0.1:8000",
            "ws": "ws://127.0.0.1:8000/ws"
        }

config = load_config()

SERVER = config["server"]
WS_SERVER = config["ws"]

# =========================
# APP
# =========================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class JesusAcademy(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("JESUS ACADEMY")
        self.geometry("1000x700")

        self.username = None
        self.ws = None
        self.room = None

        self.login_screen()

    # =========================
    # LOGIN SCREEN
    # =========================

    def login_screen(self):
        self.clear()

        ctk.CTkLabel(
            self,
            text="JESUS ACADEMY LOGIN",
            font=("Arial", 30, "bold")
        ).pack(pady=20)

        self.user_entry = ctk.CTkEntry(self, placeholder_text="Usuario")
        self.user_entry.pack(pady=10)

        self.pass_entry = ctk.CTkEntry(self, placeholder_text="Contraseña", show="*")
        self.pass_entry.pack(pady=10)

        ctk.CTkButton(self, text="LOGIN", command=self.login).pack(pady=10)
        ctk.CTkButton(self, text="REGISTER", command=self.register).pack(pady=10)

    # =========================
    # REGISTER
    # =========================

    def register(self):
        data = {
            "username": self.user_entry.get(),
            "password": self.pass_entry.get()
        }

        r = requests.post(f"{SERVER}/register", json=data)

        messagebox.showinfo("REGISTER", r.text)

    # =========================
    # LOGIN
    # =========================

    def login(self):
        data = {
            "username": self.user_entry.get(),
            "password": self.pass_entry.get()
        }

        r = requests.post(f"{SERVER}/login", json=data)

        if "error" in r.text:
            messagebox.showerror("ERROR", r.text)
            return

        self.username = data["username"]

        messagebox.showinfo("OK", "Login correcto")

        self.room_screen()

    # =========================
    # ROOM SCREEN
    # =========================

    def room_screen(self):
        self.clear()

        ctk.CTkLabel(
            self,
            text="SALAS JESUS ACADEMY",
            font=("Arial", 28, "bold")
        ).pack(pady=20)

        self.room_entry = ctk.CTkEntry(self, placeholder_text="Código de sala")
        self.room_entry.pack(pady=10)

        ctk.CTkButton(self, text="CREAR / ENTRAR SALA", command=self.connect_room).pack(pady=10)

        self.chat_box = ctk.CTkTextbox(self, width=700, height=300)
        self.chat_box.pack(pady=20)

        self.msg_entry = ctk.CTkEntry(self, placeholder_text="Mensaje")
        self.msg_entry.pack(pady=10)

        ctk.CTkButton(self, text="ENVIAR", command=self.send_message).pack(pady=10)

    # =========================
    # WEBSOCKET
    # =========================

    def connect_room(self):
        self.room = self.room_entry.get()

        self.ws = websocket.WebSocketApp(
            f"{WS_SERVER}/{self.room}",
            on_message=self.on_message
        )

        threading.Thread(target=self.ws.run_forever, daemon=True).start()

        messagebox.showinfo("ROOM", f"Conectado a sala {self.room}")

    def on_message(self, ws, message):
        self.chat_box.insert("end", message + "\n")

    def send_message(self):
        msg = f"{self.username}: {self.msg_entry.get()}"
        self.ws.send(json.dumps(msg))
        self.msg_entry.delete(0, "end")

    # =========================
    # UTILS
    # =========================

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

# =========================
# RUN
# =========================

app = JesusAcademy()
app.mainloop()