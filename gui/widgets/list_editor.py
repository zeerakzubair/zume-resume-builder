"""Reusable widget for editing a list of strings"""

import tkinter as tk
from tkinter import ttk


class ListEditor(ttk.Frame):
    """Widget for editing a list of strings with add/edit/delete/reorder"""

    def __init__(self, parent, on_change=None, height=6):
        super().__init__(parent)
        self.on_change = on_change
        self.height = height
        self._create_widgets()

    def _create_widgets(self):
        # Listbox with scrollbar
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            height=self.height
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Double-click to edit
        self.listbox.bind('<Double-Button-1>', lambda e: self._edit_item())

        # Entry for new/edit item
        entry_frame = ttk.Frame(self)
        entry_frame.pack(fill=tk.X, pady=(5, 0))

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.entry_var)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.entry.bind('<Return>', lambda e: self._add_item())

        ttk.Button(entry_frame, text="Add", command=self._add_item, width=6).pack(side=tk.LEFT)

        # Action buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Button(btn_frame, text="Edit", command=self._edit_item, width=6).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Button(btn_frame, text="Delete", command=self._delete_item, width=6).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Up", command=self._move_up, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Down", command=self._move_down, width=4).pack(side=tk.LEFT, padx=2)

    def set_items(self, items):
        """Set list contents"""
        self.listbox.delete(0, tk.END)
        for item in (items or []):
            self.listbox.insert(tk.END, item)

    def get_items(self):
        """Get list contents"""
        return list(self.listbox.get(0, tk.END))

    def _add_item(self):
        text = self.entry_var.get().strip()
        if text:
            self.listbox.insert(tk.END, text)
            self.entry_var.set("")
            self._notify_change()

    def _edit_item(self):
        selection = self.listbox.curselection()
        if selection:
            idx = selection[0]
            current = self.listbox.get(idx)
            self.entry_var.set(current)
            self.listbox.delete(idx)
            self.entry.focus_set()
            self.entry.select_range(0, tk.END)

    def _delete_item(self):
        selection = self.listbox.curselection()
        if selection:
            self.listbox.delete(selection[0])
            self._notify_change()

    def _move_up(self):
        selection = self.listbox.curselection()
        if selection and selection[0] > 0:
            idx = selection[0]
            item = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx - 1, item)
            self.listbox.selection_set(idx - 1)
            self._notify_change()

    def _move_down(self):
        selection = self.listbox.curselection()
        if selection and selection[0] < self.listbox.size() - 1:
            idx = selection[0]
            item = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx + 1, item)
            self.listbox.selection_set(idx + 1)
            self._notify_change()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
