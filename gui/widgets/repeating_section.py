"""Reusable widget for editing repeating sections (experience, projects, etc.)"""

import tkinter as tk
from tkinter import ttk
from gui.widgets.list_editor import ListEditor


class RepeatingSectionWidget(ttk.Frame):
    """Master-detail widget for editing repeating items"""

    def __init__(self, parent, fields_config, display_field='name', on_change=None):
        """
        Args:
            parent: Parent widget
            fields_config: List of tuples (field_name, field_label, field_type)
                          field_type: 'entry', 'text', 'list'
            display_field: Field to show in the items listbox
            on_change: Callback when data changes
        """
        super().__init__(parent)
        self.fields_config = fields_config
        self.display_field = display_field
        self.on_change = on_change
        self.items = []
        self.current_index = -1
        self.widgets = {}

        self._create_widgets()

    def _create_widgets(self):
        # Main paned window
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        # Left panel - Items list
        left_frame = ttk.LabelFrame(paned, text="Items", padding=5)
        paned.add(left_frame, weight=1)

        # Listbox
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, height=10)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        self.listbox.bind('<<ListboxSelect>>', self._on_select)

        # List buttons
        list_btn_frame = ttk.Frame(left_frame)
        list_btn_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Button(list_btn_frame, text="Add New", command=self._add_item).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Button(list_btn_frame, text="Delete", command=self._delete_item).pack(side=tk.LEFT, padx=2)
        ttk.Button(list_btn_frame, text="Up", command=self._move_up, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(list_btn_frame, text="Down", command=self._move_down, width=4).pack(side=tk.LEFT, padx=2)

        # Right panel - Detail editor
        right_frame = ttk.LabelFrame(paned, text="Details", padding=5)
        paned.add(right_frame, weight=2)

        # Create scrollable detail area
        detail_canvas = tk.Canvas(right_frame)
        detail_scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=detail_canvas.yview)
        self.detail_frame = ttk.Frame(detail_canvas)

        self.detail_frame.bind(
            "<Configure>",
            lambda e: detail_canvas.configure(scrollregion=detail_canvas.bbox("all"))
        )

        detail_canvas.create_window((0, 0), window=self.detail_frame, anchor="nw")
        detail_canvas.configure(yscrollcommand=detail_scrollbar.set)

        detail_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        detail_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Create field widgets
        self._create_field_widgets()

    def _create_field_widgets(self):
        """Create widgets for each field"""
        for i, (field_name, field_label, field_type) in enumerate(self.fields_config):
            label = ttk.Label(self.detail_frame, text=f"{field_label}:")
            label.grid(row=i, column=0, sticky=tk.W, pady=2, padx=(0, 5))

            if field_type == 'entry':
                var = tk.StringVar()
                widget = ttk.Entry(self.detail_frame, textvariable=var, width=50)
                widget.grid(row=i, column=1, sticky=tk.EW, pady=2)
                widget.bind('<KeyRelease>', lambda e: self._save_current_item())
                self.widgets[field_name] = ('entry', var, widget)

            elif field_type == 'text':
                widget = tk.Text(self.detail_frame, height=4, width=50, wrap=tk.WORD)
                widget.grid(row=i, column=1, sticky=tk.EW, pady=2)
                widget.bind('<KeyRelease>', lambda e: self._save_current_item())
                self.widgets[field_name] = ('text', None, widget)

            elif field_type == 'list':
                widget = ListEditor(self.detail_frame, on_change=self._save_current_item, height=5)
                widget.grid(row=i, column=1, sticky=tk.EW, pady=2)
                self.widgets[field_name] = ('list', None, widget)

        self.detail_frame.columnconfigure(1, weight=1)

    def set_items(self, items):
        """Set all items"""
        self.items = list(items) if items else []
        self._refresh_listbox()
        self.current_index = -1
        self._clear_details()

    def get_items(self):
        """Get all items"""
        self._save_current_item()
        return self.items

    def _refresh_listbox(self):
        """Refresh the listbox display"""
        self.listbox.delete(0, tk.END)
        for item in self.items:
            display_text = item.get(self.display_field, '(No name)')
            self.listbox.insert(tk.END, display_text)

    def _on_select(self, event):
        """Handle listbox selection"""
        selection = self.listbox.curselection()
        if selection:
            self._save_current_item()
            self.current_index = selection[0]
            self._load_item(self.items[self.current_index])

    def _load_item(self, item):
        """Load item data into detail widgets"""
        for field_name, field_label, field_type in self.fields_config:
            widget_info = self.widgets.get(field_name)
            if not widget_info:
                continue

            wtype, var, widget = widget_info
            value = item.get(field_name, '')

            if wtype == 'entry':
                var.set(value if value else '')
            elif wtype == 'text':
                widget.delete('1.0', tk.END)
                widget.insert('1.0', value if value else '')
            elif wtype == 'list':
                widget.set_items(value if value else [])

    def _save_current_item(self):
        """Save current detail data back to item"""
        if self.current_index < 0 or self.current_index >= len(self.items):
            return

        item = self.items[self.current_index]

        for field_name, field_label, field_type in self.fields_config:
            widget_info = self.widgets.get(field_name)
            if not widget_info:
                continue

            wtype, var, widget = widget_info

            if wtype == 'entry':
                item[field_name] = var.get()
            elif wtype == 'text':
                item[field_name] = widget.get('1.0', tk.END).strip()
            elif wtype == 'list':
                item[field_name] = widget.get_items()

        # Update listbox display
        display_text = item.get(self.display_field, '(No name)')
        self.listbox.delete(self.current_index)
        self.listbox.insert(self.current_index, display_text)
        self.listbox.selection_set(self.current_index)

        self._notify_change()

    def _clear_details(self):
        """Clear all detail widgets"""
        for field_name, field_label, field_type in self.fields_config:
            widget_info = self.widgets.get(field_name)
            if not widget_info:
                continue

            wtype, var, widget = widget_info

            if wtype == 'entry':
                var.set('')
            elif wtype == 'text':
                widget.delete('1.0', tk.END)
            elif wtype == 'list':
                widget.set_items([])

    def _add_item(self):
        """Add a new item"""
        new_item = {}
        for field_name, field_label, field_type in self.fields_config:
            if field_type == 'list':
                new_item[field_name] = []
            else:
                new_item[field_name] = ''

        self.items.append(new_item)
        self._refresh_listbox()
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(tk.END)
        self.current_index = len(self.items) - 1
        self._load_item(new_item)
        self._notify_change()

    def _delete_item(self):
        """Delete selected item"""
        if self.current_index >= 0 and self.current_index < len(self.items):
            del self.items[self.current_index]
            self._refresh_listbox()
            self.current_index = -1
            self._clear_details()
            self._notify_change()

    def _move_up(self):
        """Move selected item up"""
        if self.current_index > 0:
            self._save_current_item()
            idx = self.current_index
            self.items[idx], self.items[idx - 1] = self.items[idx - 1], self.items[idx]
            self._refresh_listbox()
            self.current_index = idx - 1
            self.listbox.selection_set(self.current_index)
            self._notify_change()

    def _move_down(self):
        """Move selected item down"""
        if self.current_index >= 0 and self.current_index < len(self.items) - 1:
            self._save_current_item()
            idx = self.current_index
            self.items[idx], self.items[idx + 1] = self.items[idx + 1], self.items[idx]
            self._refresh_listbox()
            self.current_index = idx + 1
            self.listbox.selection_set(self.current_index)
            self._notify_change()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
