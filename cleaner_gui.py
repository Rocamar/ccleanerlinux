#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import threading

# Path to the backend script
SCRIPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "linuxmint-cleaner.sh")

class CleanerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux Mint Cleaner")
        self.geometry("500x450")
        self.resizable(False, False)
        
        # Style
        style = ttk.Style(self)
        style.theme_use('clam')
        
        # Header
        header_frame = tk.Frame(self, bg="#4CAF50", height=60)
        header_frame.pack(fill="x")
        header_label = tk.Label(header_frame, text="System Cleaner", font=("Helvetica", 18, "bold"), bg="#4CAF50", fg="white")
        header_label.pack(pady=15)

        # Options Frame
        options_frame = ttk.LabelFrame(self, text="Select items to clean")
        options_frame.pack(padx=20, pady=20, fill="both", expand=True)

        self.vars = {
            "apt": tk.BooleanVar(value=True),
            "thumb": tk.BooleanVar(value=True),
            "browsers": tk.BooleanVar(value=True),
            "journal": tk.BooleanVar(value=True),
            "trash": tk.BooleanVar(value=True),
            "temp": tk.BooleanVar(value=False)
        }
        
        items = [
            ("APT Cache & Unused Packages", "apt"),
            ("Thumbnail Cache", "thumb"),
            ("Browser Caches", "browsers"),
            ("System Journals (>3 days)", "journal"),
            ("Trash (All users)", "trash"),
            ("Temporary Files (>1 day)", "temp")
        ]

        for text, key in items:
            cb = ttk.Checkbutton(options_frame, text=text, variable=self.vars[key])
            cb.pack(anchor="w", padx=10, pady=5)

        # Buttons Frame
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=20)

        self.btn_clean = ttk.Button(btn_frame, text="Clean System", command=self.start_cleaning)
        self.btn_clean.pack(side="left", padx=10)
        
        self.btn_quit = ttk.Button(btn_frame, text="Exit", command=self.quit)
        self.btn_quit.pack(side="right", padx=10)

        # Log Text Area
        self.log_area = tk.Text(self, height=8, state="disabled", bg="#f0f0f0", font=("Consolas", 9))
        self.log_area.pack(padx=20, pady=(0, 20), fill="x")

    def log(self, message):
        self.log_area.config(state="normal")
        self.log_area.insert("end", message + "\n")
        self.log_area.see("end")
        self.log_area.config(state="disabled")

    def start_cleaning(self):
        flags = []
        for key, var in self.vars.items():
            if var.get():
                flags.append(f"--{key}")
        
        if not flags:
            messagebox.showinfo("Info", "No items selected for cleaning.")
            return

        # Disable button
        self.btn_clean.config(state="disabled")
        self.log("Starting cleanup...")
        
        # Threading to avoid freezing UI
        th = threading.Thread(target=self.run_process, args=(flags,))
        th.start()

    def run_process(self, flags):
        cmd = ["pkexec", SCRIPT_PATH] + flags
        try:
            process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Stats variables
            recovered_mb = "0"
            total_free_gb = "0"

            # Read output
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    text = output.strip()
                    if text.startswith("STATS:RECOVERED_MB:"):
                        recovered_mb = text.split(":")[2]
                    elif text.startswith("STATS:TOTAL_FREE_GB:"):
                        total_free_gb = text.split(":")[2]
                    else:
                        self.log(text)
            
            rc = process.poll()
            if rc == 0:
                self.log("SUCCESS: Cleanup completed.")
                msg = f"System cleaned successfully!\n\nReclaimed: {recovered_mb} MB\nTotal Free: {total_free_gb} GB"
                messagebox.showinfo("Success", msg)
            else:
                err = process.stderr.read()
                self.log(f"ERROR: Failed with code {rc}")
                self.log(f"Details: {err}")
                messagebox.showerror("Error", "Cleanup failed. See logs.")

        except Exception as e:
            self.log(f"EXCEPTION: {str(e)}")
            messagebox.showerror("Error", f"An error occurred:\n{e}")
        finally:
            self.btn_clean.config(state="normal")

if __name__ == "__main__":
    app = CleanerApp()
    app.mainloop()
