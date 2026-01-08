"""Skills tab with editable categories"""

import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from gui.widgets.list_editor import ListEditor


class SkillsTab(ttk.Frame):
    """Tab for editing technical skills with customizable categories"""

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self.skills_data = {}  # {category_key: [skills]}
        self.category_names = {}  # {category_key: display_name}
        self.current_category = None
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(self, text="Technical Skills", font=('Helvetica', 12, 'bold')).pack(
            anchor=tk.W, pady=(0, 10)
        )

        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left panel - Categories
        left_frame = ttk.LabelFrame(main_frame, text="Categories", padding=5)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # Category listbox
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.category_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            height=15,
            width=25
        )
        self.category_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.category_listbox.yview)

        self.category_listbox.bind('<<ListboxSelect>>', self._on_category_select)

        # Category buttons
        cat_btn_frame = ttk.Frame(left_frame)
        cat_btn_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Button(cat_btn_frame, text="Add", command=self._add_category, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(cat_btn_frame, text="Rename", command=self._rename_category, width=8).pack(side=tk.LEFT, padx=1)
        ttk.Button(cat_btn_frame, text="Delete", command=self._delete_category, width=8).pack(side=tk.LEFT, padx=1)

        cat_move_frame = ttk.Frame(left_frame)
        cat_move_frame.pack(fill=tk.X, pady=(2, 0))

        ttk.Button(cat_move_frame, text="Move Up", command=self._move_category_up, width=12).pack(side=tk.LEFT, padx=1)
        ttk.Button(cat_move_frame, text="Move Down", command=self._move_category_down, width=12).pack(side=tk.LEFT, padx=1)

        # Right panel - Skills in selected category
        right_frame = ttk.LabelFrame(main_frame, text="Skills in Category", padding=5)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.list_editor = ListEditor(right_frame, on_change=self._on_skills_change, height=15)
        self.list_editor.pack(fill=tk.BOTH, expand=True)

    def _refresh_category_listbox(self):
        """Refresh category listbox"""
        self.category_listbox.delete(0, tk.END)
        for key in self.skills_data.keys():
            display_name = self.category_names.get(key, key)
            self.category_listbox.insert(tk.END, display_name)

    def _on_category_select(self, event=None):
        """Handle category selection"""
        self._save_current_category()
        selection = self.category_listbox.curselection()
        if selection:
            idx = selection[0]
            keys = list(self.skills_data.keys())
            if idx < len(keys):
                self.current_category = keys[idx]
                skills = self.skills_data.get(self.current_category, [])
                self.list_editor.set_items(skills)

    def _save_current_category(self):
        """Save current category skills"""
        if self.current_category and self.current_category in self.skills_data:
            self.skills_data[self.current_category] = self.list_editor.get_items()

    def _on_skills_change(self):
        """Handle skills list change"""
        self._save_current_category()
        self._notify_change()

    def _add_category(self):
        """Add a new category"""
        name = simpledialog.askstring("Add Category", "Enter category name:", parent=self)
        if name and name.strip():
            name = name.strip()
            # Generate a key from the name
            key = name.lower().replace(' ', '_').replace('&', 'and')
            # Ensure unique key
            base_key = key
            counter = 1
            while key in self.skills_data:
                key = f"{base_key}_{counter}"
                counter += 1

            self.skills_data[key] = []
            self.category_names[key] = name
            self._refresh_category_listbox()
            # Select the new category
            self.category_listbox.selection_clear(0, tk.END)
            self.category_listbox.selection_set(tk.END)
            self._on_category_select()
            self._notify_change()

    def _rename_category(self):
        """Rename selected category"""
        selection = self.category_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a category to rename.")
            return

        idx = selection[0]
        keys = list(self.skills_data.keys())
        if idx < len(keys):
            key = keys[idx]
            current_name = self.category_names.get(key, key)

            new_name = simpledialog.askstring(
                "Rename Category",
                "Enter new name:",
                initialvalue=current_name,
                parent=self
            )
            if new_name and new_name.strip():
                self.category_names[key] = new_name.strip()
                self._refresh_category_listbox()
                self.category_listbox.selection_set(idx)
                self._notify_change()

    def _delete_category(self):
        """Delete selected category"""
        selection = self.category_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a category to delete.")
            return

        idx = selection[0]
        keys = list(self.skills_data.keys())
        if idx < len(keys):
            key = keys[idx]
            name = self.category_names.get(key, key)

            if messagebox.askyesno("Confirm Delete", f"Delete category '{name}' and all its skills?"):
                del self.skills_data[key]
                if key in self.category_names:
                    del self.category_names[key]
                self.current_category = None
                self.list_editor.set_items([])
                self._refresh_category_listbox()
                self._notify_change()

    def _move_category_up(self):
        """Move selected category up"""
        selection = self.category_listbox.curselection()
        if not selection or selection[0] == 0:
            return

        idx = selection[0]
        keys = list(self.skills_data.keys())

        # Swap in ordered dict
        new_data = {}
        new_names = {}
        for i, k in enumerate(keys):
            if i == idx - 1:
                new_data[keys[idx]] = self.skills_data[keys[idx]]
                new_names[keys[idx]] = self.category_names.get(keys[idx], keys[idx])
            elif i == idx:
                new_data[keys[idx - 1]] = self.skills_data[keys[idx - 1]]
                new_names[keys[idx - 1]] = self.category_names.get(keys[idx - 1], keys[idx - 1])
            else:
                new_data[k] = self.skills_data[k]
                new_names[k] = self.category_names.get(k, k)

        self.skills_data = new_data
        self.category_names = new_names
        self._refresh_category_listbox()
        self.category_listbox.selection_set(idx - 1)
        self._notify_change()

    def _move_category_down(self):
        """Move selected category down"""
        selection = self.category_listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        keys = list(self.skills_data.keys())

        if idx >= len(keys) - 1:
            return

        # Swap in ordered dict
        new_data = {}
        new_names = {}
        for i, k in enumerate(keys):
            if i == idx:
                new_data[keys[idx + 1]] = self.skills_data[keys[idx + 1]]
                new_names[keys[idx + 1]] = self.category_names.get(keys[idx + 1], keys[idx + 1])
            elif i == idx + 1:
                new_data[keys[idx]] = self.skills_data[keys[idx]]
                new_names[keys[idx]] = self.category_names.get(keys[idx], keys[idx])
            else:
                new_data[k] = self.skills_data[k]
                new_names[k] = self.category_names.get(k, k)

        self.skills_data = new_data
        self.category_names = new_names
        self._refresh_category_listbox()
        self.category_listbox.selection_set(idx + 1)
        self._notify_change()

    def load_data(self, data):
        """Load skills data - supports both old and new format"""
        if not data:
            data = {}

        # Check if new format (with _categories metadata)
        if '_categories' in data:
            self.category_names = dict(data.get('_categories', {}))
            self.skills_data = {k: v for k, v in data.items() if k != '_categories'}
        else:
            # Old format - generate display names from keys
            self.skills_data = dict(data)
            self.category_names = {}
            for key in self.skills_data.keys():
                # Convert key to display name
                display = key.replace('_', ' ').title()
                display = display.replace('And', '&').replace('Ai', 'AI').replace('Ml', 'ML')
                display = display.replace('Dotnet', '.NET').replace('Devops', 'DevOps')
                self.category_names[key] = display

        self._refresh_category_listbox()

        # Select first category if available
        if self.skills_data:
            self.category_listbox.selection_set(0)
            self._on_category_select()

    def get_data(self):
        """Get skills data with category metadata"""
        self._save_current_category()
        # Include category names as metadata
        result = dict(self.skills_data)
        result['_categories'] = dict(self.category_names)
        return result

    def _notify_change(self):
        if self.on_change:
            self.on_change()
