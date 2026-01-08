"""Education tab"""

import tkinter as tk
from tkinter import ttk
from gui.widgets.repeating_section import RepeatingSectionWidget


class EducationTab(ttk.Frame):
    """Tab for editing education history"""

    FIELDS = [
        ('institution', 'Institution', 'entry'),
        ('degree', 'Degree', 'entry'),
        ('field', 'Field of Study', 'entry'),
        ('location', 'Location', 'entry'),
        ('year', 'Year', 'entry'),
        ('coursework', 'Relevant Coursework', 'list'),
    ]

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(self, text="Education", font=('Helvetica', 12, 'bold')).pack(
            anchor=tk.W, pady=(0, 10)
        )

        # Instructions
        ttk.Label(self, text="Add your educational background. Most recent first.").pack(
            anchor=tk.W, pady=(0, 5)
        )

        # Repeating section widget
        self.section = RepeatingSectionWidget(
            self,
            fields_config=self.FIELDS,
            display_field='institution',
            on_change=self._notify_change
        )
        self.section.pack(fill=tk.BOTH, expand=True)

    def load_data(self, data):
        """Load education data"""
        self.section.set_items(data if data else [])

    def get_data(self):
        """Get education data"""
        return self.section.get_items()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
