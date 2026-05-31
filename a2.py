import customtkinter as ctk
import win32api
import win32con
import win32gui
import threading
import time
import random
import keyboard
import ctypes
import math
import sys

# Constantes de Janela e Estilo
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WDA_EXCLUDEFROMCAPTURE = 0x00000011

class ProvoqueiClicker(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PROVOQUEI CLICKER")
        self.geometry("380x850")
        self.resizable(False, False)
        self.configure(fg_color="#000000")
        
        # CORES VERMELHO ESCURO
        self.vermelho_principal = "#660000"
        self.vermelho_borda = "#440000"
        self.vermelho_simbolo = "#1a0000"
        self.verde_escuro = "#004d00" 
        
        self.active_master = False 
        self.running = True
        self.hotkey ="z"
        self.stream_mode = False
        self.current_priority = "Normal"

        self.setup_ui()
        
        threading.Thread(target=self.click_loop, daemon=True).start()
        threading.Thread(target=self.keyboard_logic, daemon=True).start()

    def set_priority(self, level):
        self.current_priority = level
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        prio_map = {"Low": 0x40, "Normal": 0x20, "High": 0x80}
        ctypes.windll.kernel32.SetPriorityClass(handle, prio_map.get(level, 0x20))

        for name, btn in self.prio_btns.items():
            btn.configure(fg_color=self.vermelho_principal if name == level else "transparent",
                          border_color=self.vermelho_borda if name == level else "#222")

    def toggle_stream_mode(self):
        self.stream_mode = not self.stream_mode
        hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
        
        if self.stream_mode:
            ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
            style = win32gui.GetWindowLong(hwnd, GWL_EXSTYLE)
            style |= WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(hwnd, GWL_EXSTYLE, style)
            self.btn_stream.configure(text="STREAM MODE: ON", text_color=self.verde_escuro, border_color=self.verde_escuro)
        else:
            ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, 0x0)
            style = win32gui.GetWindowLong(hwnd, GWL_EXSTYLE)
            style &= ~WS_EX_TOOLWINDOW
            win32gui.SetWindowLong(hwnd, GWL_EXSTYLE, style)
            self.btn_stream.configure(text="STREAM MODE: OFF", text_color="white", border_color="#222")
        
        win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST if self.stream_mode else win32con.HWND_NOTOPMOST, 
                              0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_FRAMECHANGED)

    def setup_ui(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, border_width=0, fg_color="#000000")
        self.main_frame.pack(fill="both", expand=True)

        self.bg_symbol = ctk.CTkLabel(self.main_frame, text="愛", font=("Arial", 160), text_color=self.vermelho_simbolo)
        self.bg_symbol.place(relx=0.5, rely=0.85, anchor="center")

        # TÍTULO ESTILIZADO E GRANDE
        ctk.CTkLabel(self.main_frame, text="𝗣𝗿𝗼𝘃𝗼𝗾𝘂𝗲𝗶 𝗖𝗹𝗶𝗰𝗸𝗲𝗿", font=("Arial", 34, "bold"), text_color=self.vermelho_principal).pack(pady=(40, 10))

        self.status_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.status_frame.pack(pady=5)
        self.led_indicator = ctk.CTkLabel(self.status_frame, text="●", font=("Arial", 28), text_color="#151515")
        self.led_indicator.grid(row=0, column=0, padx=5)
        self.label_status_text = ctk.CTkLabel(self.status_frame, text="OFFLINE", font=("Arial", 14, "bold"), text_color="#444")
        self.label_status_text.grid(row=0, column=1, padx=5)

        self.btn_stream = ctk.CTkButton(self.main_frame, text="STREAM MODE: OFF", fg_color="#080808", border_width=1, border_color="#222", command=self.toggle_stream_mode)
        self.btn_stream.pack(pady=10, padx=35, fill="x")

        self.prio_frame = ctk.CTkFrame(self.main_frame, fg_color="#050505", border_width=1, border_color="#1a1a1a")
        self.prio_frame.pack(padx=35, pady=10, fill="x")
        ctk.CTkLabel(self.prio_frame, text="Prioridade do Processo", font=("Arial", 11, "bold"), text_color="white").pack(pady=5)
        
        btn_container = ctk.CTkFrame(self.prio_frame, fg_color="transparent")
        btn_container.pack(fill="x", padx=5, pady=5)
        
        self.prio_btns = {}
        for p in ["Low", "Normal", "High"]:
            btn = ctk.CTkButton(btn_container, text=p, width=80, height=32, fg_color="transparent", border_width=1, border_color="#222", command=lambda x=p: self.set_priority(x))
            btn.pack(side="left", expand=True, padx=2)
            self.prio_btns[p] = btn
        self.set_priority("Normal")

        self.label_min = ctk.CTkLabel(self.main_frame, text="MIN CPS: 15", font=("Arial", 12, "bold"), text_color="white")
        self.label_min.pack(pady=(20, 0))
        self.slider_min = ctk.CTkSlider(self.main_frame, from_=1, to=25, number_of_steps=24, button_color=self.vermelho_principal, progress_color=self.vermelho_principal, command=lambda v: self.label_min.configure(text=f"MIN CPS: {int(v)}"))
        self.slider_min.set(15)
        self.slider_min.pack(pady=5, padx=35, fill="x")

        self.label_max = ctk.CTkLabel(self.main_frame, text="MAX CPS: 15", font=("Arial", 12, "bold"), text_color="white")
        self.label_max.pack(pady=(10, 0))
        self.slider_max = ctk.CTkSlider(self.main_frame, from_=1, to=25, number_of_steps=24, button_color=self.vermelho_principal, progress_color=self.vermelho_principal, command=lambda v: self.label_max.configure(text=f"MAX CPS: {int(v)}"))
        self.slider_max.set(15)
        self.slider_max.pack(pady=5, padx=35, fill="x")

        self.btn_bind = ctk.CTkButton(self.main_frame, text=f"HOTKEY: {self.hotkey.upper()}", fg_color="#080808", border_width=1, border_color=self.vermelho_principal, command=self.start_binding)
        self.btn_bind.pack(pady=25, padx=35, fill="x")

        self.btn_destruct = ctk.CTkButton(self.main_frame, text="DESTRUCT", fg_color=self.vermelho_principal, hover_color=self.vermelho_borda, text_color="white", command=self.on_closing)
        self.btn_destruct.pack(pady=10, padx=35, fill="x")

        # RODAPÉ COM CRÉDITO NO CANTO
        self.footer = ctk.CTkLabel(self.main_frame, text="Made By: provoqueixd", font=("Arial", 10, "italic"), text_color="#333")
        self.footer.place(relx=0.97, rely=0.98, anchor="se")

    def start_binding(self):
        self.btn_bind.configure(text="...")
        threading.Thread(target=self.wait_for_key, daemon=True).start()

    def wait_for_key(self):
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            self.hotkey = event.name
            self.btn_bind.configure(text=f"HOTKEY: {self.hotkey.upper()}")

    def click_loop(self):
        winmm = ctypes.WinDLL('winmm')
        winmm.timeBeginPeriod(1)
        last_click_time = time.perf_counter()
        variation_step = 0
        
        while self.running:
            is_mouse_down = win32api.GetAsyncKeyState(0x01) & 0x8000
            if self.active_master and is_mouse_down:
                hwnd = win32gui.GetForegroundWindow()
                title = win32gui.GetWindowText(hwnd).lower()
                
                if any(x in title for x in ["minecraft", "lunar", "badlion", "feather", "javaw"]):
                    min_v = int(self.slider_min.get())
                    max_v = int(self.slider_max.get())

                    if self.current_priority == "High":
                        cps = max_v
                    elif self.current_priority == "Normal":
                        variation_step += 0.07
                        if min_v == max_v:
                            amplitude = 0.7 
                            offset = min_v - 0.2
                        else:
                            amplitude = (max_v - min_v) / 2
                            offset = min_v + amplitude
                        cps = offset + math.sin(variation_step) * amplitude
                        if cps > (max_v + 0.5): cps = max_v + 0.2
                        
                    else: 
                        variation_step += 0.05
                        cps = (min_v - 0.8) + math.sin(variation_step) * 0.4

                    interval = 1.0 / cps
                    current_time = time.perf_counter()
                    
                    if current_time - last_click_time >= interval:
                        win32gui.PostMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, 0)
                        time.sleep(0.010) 
                        win32gui.PostMessage(hwnd, win32con.WM_LBUTTONUP, 0, 0)
                        last_click_time = current_time
                else:
                    time.sleep(0.1)
            else:
                variation_step = 0
                time.sleep(0.01)
        winmm.timeEndPeriod(1)

    def keyboard_logic(self):
        while self.running:
            if keyboard.is_pressed(self.hotkey):
                self.active_master = not self.active_master
                self.update_ui_status()
                time.sleep(0.3)
            time.sleep(0.01)

    def update_ui_status(self):
        color = self.verde_escuro if self.active_master else "#151515"
        txt = "ACTIVE" if self.active_master else "OFFLINE"
        self.led_indicator.configure(text_color=color)
        self.label_status_text.configure(text=txt, text_color=self.verde_escuro if self.active_master else "#444")

    def on_closing(self):
        self.running = False
        self.destroy()

if __name__ == "__main__":
    app = ProvoqueiClicker()
    app.mainloop()