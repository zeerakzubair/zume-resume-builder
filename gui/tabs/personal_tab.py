"""Personal information tab"""

import tkinter as tk
from tkinter import ttk


class PersonalInfoTab(ttk.Frame):
    """Tab for editing personal information"""

    FIELDS = [
        ('name', 'Full Name'),
        ('headline', 'Headline'),
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('location', 'Location'),
        ('linkedin', 'LinkedIn URL'),
        ('github', 'GitHub URL'),
    ]

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self.vars = {}
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(self, text="Personal Information", font=('Helvetica', 12, 'bold')).grid(
            row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 15)
        )

        # Create fields
        for i, (field_name, field_label) in enumerate(self.FIELDS, start=1):
            ttk.Label(self, text=f"{field_label}:").grid(
                row=i, column=0, sticky=tk.W, pady=5, padx=(0, 10)
            )

            var = tk.StringVar()
            entry = ttk.Entry(self, textvariable=var, width=60)
            entry.grid(row=i, column=1, sticky=tk.EW, pady=5)
            entry.bind('<KeyRelease>', lambda e: self._notify_change())

            self.vars[field_name] = var

        self.columnconfigure(1, weight=1)

    def load_data(self, data):
        """Load personal data into form"""
        if not data:
            data = {}
        for field_name, _ in self.FIELDS:
            value = data.get(field_name, '')
            self.vars[field_name].set(value if value else '')

    def get_data(self):
        """Get personal data from form"""
        return {field_name: self.vars[field_name].get() for field_name, _ in self.FIELDS}

    def _notify_change(self):
        if self.on_change:
            self.on_change()
