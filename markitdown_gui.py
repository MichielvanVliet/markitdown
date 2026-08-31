#!/usr/bin/env python3
"""Local GUI for converting documents to Markdown using Microsoft's markitdown library.

Run with: python markitdown_gui.py
Requires: pip install -r requirements.txt
"""
import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from markitdown import MarkItDown

FILETYPES = [
    ("All supported", "*.pdf *.docx *.doc *.pptx *.ppt *.xlsx *.xls *.csv "
                       "*.html *.htm *.txt *.json *.xml *.zip *.epub "
                       "*.jpg *.jpeg *.png *.mp3 *.wav *.msg"),
    ("All files", "*.*"),
]


class MarkItDownGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MarkItDown - Convert Documents to Markdown")
        self.geometry("700x520")
        self.minsize(600, 420)

        self.files = []
        self.output_dir = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "markitdown_output"))
        self.result_queue = queue.Queue()
        self.converter = MarkItDown()

        self._build_widgets()
        self.after(100, self._poll_queue)

    def _build_widgets(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Button(top, text="Add Files...", command=self.add_files).pack(side="left")
        ttk.Button(top, text="Add Folder...", command=self.add_folder).pack(side="left", padx=6)
        ttk.Button(top, text="Clear List", command=self.clear_files).pack(side="left")

        list_frame = ttk.Frame(self, padding=(10, 0))
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(list_frame, selectmode="extended")
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        out_frame = ttk.Frame(self, padding=10)
        out_frame.pack(fill="x")
        ttk.Label(out_frame, text="Output folder:").pack(side="left")
        ttk.Entry(out_frame, textvariable=self.output_dir).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(out_frame, text="Browse...", command=self.choose_output_dir).pack(side="left")

        action_frame = ttk.Frame(self, padding=10)
        action_frame.pack(fill="x")
        self.convert_btn = ttk.Button(action_frame, text="Convert to Markdown", command=self.start_conversion)
        self.convert_btn.pack(side="left")
        self.progress = ttk.Progressbar(action_frame, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True, padx=10)

        log_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        log_frame.pack(fill="both", expand=True)
        ttk.Label(log_frame, text="Log:").pack(anchor="w")
        self.log = tk.Text(log_frame, height=8, state="disabled")
        self.log.pack(fill="both", expand=True)

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Select documents", filetypes=FILETYPES)
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                self.listbox.insert("end", p)

    def add_folder(self):
        folder = filedialog.askdirectory(title="Select a folder")
        if not folder:
            return
        for root, _dirs, filenames in os.walk(folder):
            for name in filenames:
                p = os.path.join(root, name)
                if p not in self.files:
                    self.files.append(p)
                    self.listbox.insert("end", p)

    def clear_files(self):
        self.files.clear()
        self.listbox.delete(0, "end")

    def choose_output_dir(self):
        folder = filedialog.askdirectory(title="Select output folder")
        if folder:
            self.output_dir.set(folder)

    def _log(self, message):
        self.log.config(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def start_conversion(self):
        if not self.files:
            messagebox.showwarning("No files", "Add at least one file to convert.")
            return
        out_dir = self.output_dir.get().strip()
        if not out_dir:
            messagebox.showwarning("No output folder", "Choose an output folder.")
            return
        os.makedirs(out_dir, exist_ok=True)

        self.convert_btn.config(state="disabled")
        self.progress.config(maximum=len(self.files), value=0)
        threading.Thread(target=self._convert_worker, args=(list(self.files), out_dir), daemon=True).start()

    def _convert_worker(self, files, out_dir):
        for path in files:
            try:
                result = self.converter.convert(path)
                base = os.path.splitext(os.path.basename(path))[0]
                out_path = os.path.join(out_dir, base + ".md")
                # Avoid overwriting an existing file of the same name.
                counter = 1
                while os.path.exists(out_path):
                    out_path = os.path.join(out_dir, f"{base}_{counter}.md")
                    counter += 1
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(result.text_content)
                self.result_queue.put(("ok", path, out_path))
            except Exception as exc:  # noqa: BLE001 - report any conversion failure to the GUI
                self.result_queue.put(("error", path, str(exc)))
        self.result_queue.put(("done", None, None))

    def _poll_queue(self):
        try:
            while True:
                status, path, info = self.result_queue.get_nowait()
                if status == "ok":
                    self._log(f"Converted: {path} -> {info}")
                    self.progress.step(1)
                elif status == "error":
                    self._log(f"FAILED: {path} ({info})")
                    self.progress.step(1)
                elif status == "done":
                    self.convert_btn.config(state="normal")
                    self._log("Conversion finished.")
                    messagebox.showinfo("Done", "Conversion finished. See the log for details.")
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)


if __name__ == "__main__":
    app = MarkItDownGUI()
    app.mainloop()
