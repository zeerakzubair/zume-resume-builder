"""Projects tab"""

import tkinter as tk
from tkinter import ttk
from gui.widgets.repeating_section import RepeatingSectionWidget


class ProjectsTab(ttk.Frame):
    """Tab for editing key projects"""

    FIELDS = [
        ('name', 'Project Name', 'entry'),
        ('role', 'Role (optional)', 'entry'),
        ('duration', 'Duration (optional)', 'entry'),
        ('highlights', 'Highlights', 'list'),
    ]

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(self, text="Key Projects", font=('Helvetica', 12, 'bold')).pack(
            anchor=tk.W, pady=(0, 10)
        )

        # Instructions
        ttk.Label(self, text="Add notable projects that showcase your skills.").pack(
            anchor=tk.W, pady=(0, 5)
        )

        # Repeating section widget
        self.section = RepeatingSectionWidget(
            self,
            fields_config=self.FIELDS,
            display_field='name',
            on_change=self._notify_change
        )
        self.section.pack(fill=tk.BOTH, expand=True)

    def load_data(self, data):
        """Load projects data"""
        self.section.set_items(data if data else [])

    def get_data(self):
        """Get projects data"""
        return self.section.get_items()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
