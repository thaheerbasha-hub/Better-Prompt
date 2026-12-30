#!/usr/bin/env python3
"""Better Prompt — improves any sentence/prompt for AI agents.

Two engines: ChatGPT (OpenAI) and Gemini (Google). Stdlib only.
Run: python app.py
"""

import json
import os
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import urllib.request
import urllib.error

APP_NAME = "Better Prompt"
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

SYSTEM_PROMPT = (
    "You rewrite user prompts to be maximally effective for AI agents. "
    "Fix all spelling and grammar errors, remove redundancy, tighten wording, "
    "and structure the result so an AI agent understands the intent precisely. "
    "Output ONLY the improved prompt, no explanations, no preamble."
)

SETTINGS_TEMPLATE = {
    "api_keys": {"chatgpt": "", "gemini": ""},
    "default_engine": "chatgpt",
    "temperature": 0.3,
}


def load_config():
    cfg = json.loads(json.dumps(SETTINGS_TEMPLATE))
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k in cfg:
            if k in data:
                cfg[k] = data[k]
        for k in cfg["api_keys"]:
            if k in data.get("api_keys", {}):
                cfg["api_keys"][k] = data["api_keys"][k]
    except (OSError, ValueError):
        pass
    return cfg


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def call_openai(api_key, prompt):
    body = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()


def call_gemini(api_key, prompt):
    body = json.dumps({
        "contents": [{"parts": [{"text": SYSTEM_PROMPT + "\n\n" + prompt}]}],
        "generationConfig": {"temperature": 0.3},
    }).encode("utf-8")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={api_key}"
    )
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()


ENGINES = {
    "ChatGPT": ("chatgpt", call_openai),
    "Gemini": ("gemini", call_gemini),
}


class BetterPromptApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("760x620")
        self.minsize(640, 520)
        self.cfg = load_config()

        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Engine:").pack(side=tk.LEFT)
        self.engine_var = tk.StringVar(
            value=self.cfg["default_engine"].capitalize()
        )
        self.engine_combo = ttk.Combobox(
            top,
            textvariable=self.engine_var,
            values=list(ENGINES.keys()),
            state="readonly",
            width=12,
        )
        self.engine_combo.pack(side=tk.LEFT, padx=6)
        self.engine_combo.bind("<<ComboboxSelected>>", lambda e: self._save_default())

        self.status_label = ttk.Label(top, text="Ready", foreground="gray")
        self.status_label.pack(side=tk.RIGHT)

        mid = ttk.Frame(self, padding=(10, 0))
        mid.pack(fill=tk.BOTH, expand=True)

        ttk.Label(mid, text="Your prompt:").pack(anchor=tk.W)
        self.input_text = scrolledtext.ScrolledText(mid, height=8, wrap=tk.WORD)
        self.input_text.pack(fill=tk.X, pady=(2, 8))

        btn_row = ttk.Frame(mid)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        self.improve_btn = ttk.Button(
            btn_row, text="Improve Prompt", command=self.improve
        )
        self.improve_btn.pack(side=tk.LEFT)
        ttk.Button(btn_row, text="Settings…", command=self.open_settings).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(btn_row, text="Clear", command=self.clear_all).pack(side=tk.LEFT)

        ttk.Label(mid, text="Improved prompt:").pack(anchor=tk.W)
        self.output_text = scrolledtext.ScrolledText(mid, height=10, wrap=tk.WORD)
        self.output_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))

        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def _save_default(self):
        self.cfg["default_engine"] = self.engine_var.get().lower()
        save_config(self.cfg)

    def _set_status(self, text, color="gray"):
        self.status_label.config(text=text, foreground=color)
        self.update_idletasks()

    def improve(self):
        prompt = self.input_text.get("1.0", tk.END).strip()
        if not prompt:
            messagebox.showwarning(APP_NAME, "Please type a prompt first.")
            return

        engine_name = self.engine_var.get()
        key_field, call_fn = ENGINES[engine_name]
        api_key = self.cfg["api_keys"].get(key_field, "").strip()
        if not api_key:
            messagebox.showwarning(
                APP_NAME,
                f"No {engine_name} API key set. Open Settings… and add it.",
            )
            return

        self.improve_btn.config(state=tk.DISABLED)
        self._set_status(f"Improving with {engine_name}…", "blue")
        self.update()

        try:
            result = call_fn(api_key, prompt)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            self._set_status("Error", "red")
            messagebox.showerror(APP_NAME, f"API error ({e.code}):\n{detail[:400]}")
            return
        except Exception as e:
            self._set_status("Error", "red")
            messagebox.showerror(APP_NAME, f"Request failed:\n{e}")
            return
        finally:
            self.improve_btn.config(state=tk.NORMAL)
            self._set_status("Ready")

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", result)

    def clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self._set_status("Ready")

    def open_settings(self):
        SettingsDialog(self)


class SettingsDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Settings")
        self.resizable(False, False)
        self.transient(parent)
        self.parent = parent
        self.cfg = parent.cfg

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="API keys are stored locally in config.json (not committed to git).",
            foreground="gray",
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        self.vars = {}
        for i, (label, key) in enumerate(
            [("ChatGPT (OpenAI) API key:", "chatgpt"), ("Gemini API key:", "gemini")],
            start=1,
        ):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=4)
            var = tk.StringVar(value=self.cfg["api_keys"].get(key, ""))
            self.vars[key] = var
            entry = ttk.Entry(frame, textvariable=var, width=42, show="•")
            entry.grid(row=i, column=1, pady=4, padx=(8, 0))

        btn_row = ttk.Frame(frame)
        btn_row.grid(row=3, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btn_row, text="Save", command=self.save).pack(side=tk.LEFT)
        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(
            side=tk.LEFT, padx=6
        )

        self.grab_set()

    def save(self):
        for key, var in self.vars.items():
            self.cfg["api_keys"][key] = var.get().strip()
        save_config(self.cfg)
        self.destroy()


if __name__ == "__main__":
    app = BetterPromptApp()
    app.mainloop()
