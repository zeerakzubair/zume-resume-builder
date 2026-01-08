"""Summary tab"""

import tkinter as tk
from tkinter import ttk


class SummaryTab(ttk.Frame):
    """Tab for editing professional summary"""

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(self, text="Professional Summary", font=('Helvetica', 12, 'bold')).pack(
            anchor=tk.W, pady=(0, 10)
        )

        # Instructions
        ttk.Label(self, text="Write a compelling summary of your professional background:").pack(
            anchor=tk.W, pady=(0, 5)
        )

        # Text widget with scrollbar
        text_frame = ttk.Frame(self)
        text_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=('Helvetica', 10),
            height=15
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.text.yview)

        self.text.bind('<KeyRelease>', lambda e: self._notify_change())

        # Character count
        self.char_count_var = tk.StringVar(value="Characters: 0")
        ttk.Label(self, textvariable=self.char_count_var).pack(anchor=tk.E, pady=(5, 0))

        self.text.bind('<KeyRelease>', self._update_char_count)

    def _update_char_count(self, event=None):
        content = self.text.get('1.0', tk.END).strip()
        count = len(content)
        self.char_count_var.set(f"Characters: {count}")
        self._notify_change()

    def load_data(self, data):
        """Load summary text"""
        self.text.delete('1.0', tk.END)
        if data:
            self.text.insert('1.0', data)
        self._update_char_count()

    def get_data(self):
        """Get summary text"""
        return self.text.get('1.0', tk.END).strip()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
