"""Raw YAML editor tab"""

import tkinter as tk
from tkinter import ttk, messagebox

from utils.yaml_handler import YAMLHandler


class YAMLTab(ttk.Frame):
    """Tab for direct YAML editing"""

    def __init__(self, parent, on_change=None, on_apply=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self.on_apply = on_apply  # Callback to apply changes to other tabs
        self._create_widgets()

    def _create_widgets(self):
        # Title
        ttk.Label(
            self,
            text="Raw YAML Editor",
            font=('Helvetica', 12, 'bold')
        ).pack(anchor=tk.W, pady=(0, 5))

        # Warning label
        warning_frame = ttk.Frame(self)
        warning_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            warning_frame,
            text="Warning: ",
            foreground='red',
            font=('Helvetica', 9, 'bold')
        ).pack(side=tk.LEFT)

        ttk.Label(
            warning_frame,
            text="Changes here will override all form-based edits when you click 'Apply to Forms'.",
            foreground='red'
        ).pack(side=tk.LEFT)

        # Status label
        self.status_var = tk.StringVar(value="")
        self.status_label = ttk.Label(self, textvariable=self.status_var)
        self.status_label.pack(anchor=tk.W, pady=(0, 5))

        # Text editor with scrollbars
        editor_frame = ttk.Frame(self)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        # Vertical scrollbar
        v_scrollbar = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Horizontal scrollbar
        h_scrollbar = ttk.Scrollbar(editor_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Line numbers canvas
        self.line_numbers = tk.Canvas(
            editor_frame,
            width=40,
            bg='#f0f0f0',
            highlightthickness=0
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        # Text widget
        self.text_editor = tk.Text(
            editor_frame,
            wrap=tk.NONE,
            undo=True,
            font=('Consolas', 10),
            yscrollcommand=self._on_scroll_y,
            xscrollcommand=h_scrollbar.set,
            tabs=('2c',)  # 2 character tab stops for YAML
        )
        self.text_editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scrollbar.config(command=self._on_scrollbar_y)
        h_scrollbar.config(command=self.text_editor.xview)

        # Bind events for line numbers
        self.text_editor.bind('<KeyRelease>', self._on_text_change)
        self.text_editor.bind('<MouseWheel>', self._on_mousewheel)
        self.text_editor.bind('<<Modified>>', self._on_modified)

        # Button frame
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            btn_frame,
            text="Validate YAML",
            command=self._validate
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            btn_frame,
            text="Apply to Forms",
            command=self._apply_changes
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            btn_frame,
            text="Format / Prettify",
            command=self._format_yaml
        ).pack(side=tk.LEFT, padx=(0, 5))

        # Info label
        ttk.Label(
            self,
            text="Tip: Use Ctrl+Z to undo, Ctrl+Y to redo. Tab inserts 2 spaces for YAML indentation.",
            foreground='gray'
        ).pack(anchor=tk.W, pady=(10, 0))

        # Initial line numbers update
        self.after(100, self._update_line_numbers)

    def _on_scroll_y(self, *args):
        """Handle text widget scroll"""
        self._update_line_numbers()
        # Forward to scrollbar
        return True

    def _on_scrollbar_y(self, *args):
        """Handle scrollbar movement"""
        self.text_editor.yview(*args)
        self._update_line_numbers()

    def _on_mousewheel(self, event):
        """Handle mouse wheel scroll"""
        self.after(10, self._update_line_numbers)

    def _on_text_change(self, event=None):
        """Handle text changes"""
        self._update_line_numbers()

    def _on_modified(self, event=None):
        """Handle text modification"""
        if self.text_editor.edit_modified():
            self._notify_change()
            self.text_editor.edit_modified(False)

    def _update_line_numbers(self):
        """Update line numbers display"""
        self.line_numbers.delete('all')

        # Get the visible range
        first_visible = self.text_editor.index('@0,0')
        last_visible = self.text_editor.index(f'@0,{self.text_editor.winfo_height()}')

        first_line = int(first_visible.split('.')[0])
        last_line = int(last_visible.split('.')[0])

        # Get total lines
        total_lines = int(self.text_editor.index('end-1c').split('.')[0])

        # Draw line numbers
        for line_num in range(first_line, min(last_line + 1, total_lines + 1)):
            # Get y coordinate for this line
            dline = self.text_editor.dlineinfo(f'{line_num}.0')
            if dline:
                y = dline[1]
                self.line_numbers.create_text(
                    35, y,
                    anchor='ne',
                    text=str(line_num),
                    font=('Consolas', 10),
                    fill='#666666'
                )

    def _validate(self):
        """Validate YAML syntax"""
        yaml_content = self.text_editor.get('1.0', tk.END)
        is_valid, error = YAMLHandler.validate_yaml(yaml_content)

        if is_valid:
            self.status_var.set("YAML is valid")
            self.status_label.config(foreground='green')
            messagebox.showinfo("Validation", "YAML syntax is valid!")
        else:
            self.status_var.set(f"Invalid YAML: {error[:50]}...")
            self.status_label.config(foreground='red')
            messagebox.showerror("Validation Error", f"Invalid YAML syntax:\n\n{error}")

        return is_valid

    def _apply_changes(self):
        """Apply YAML changes to form tabs"""
        yaml_content = self.text_editor.get('1.0', tk.END)

        # First validate
        is_valid, error = YAMLHandler.validate_yaml(yaml_content)
        if not is_valid:
            messagebox.showerror(
                "Cannot Apply",
                f"Invalid YAML syntax. Please fix errors first:\n\n{error}"
            )
            return

        # Confirm application
        result = messagebox.askyesno(
            "Apply Changes",
            "This will update all form tabs with the YAML content.\n\n"
            "Any unsaved changes in the forms will be lost.\n\n"
            "Continue?"
        )

        if result and self.on_apply:
            try:
                data = YAMLHandler.from_yaml_string(yaml_content)
                self.on_apply(data)
                self.status_var.set("Changes applied to forms")
                self.status_label.config(foreground='green')
                messagebox.showinfo("Success", "Changes applied to all form tabs!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to apply changes:\n{e}")

    def _format_yaml(self):
        """Format/prettify the YAML content"""
        yaml_content = self.text_editor.get('1.0', tk.END)

        # First validate
        is_valid, error = YAMLHandler.validate_yaml(yaml_content)
        if not is_valid:
            messagebox.showerror(
                "Cannot Format",
                f"Invalid YAML syntax. Please fix errors first:\n\n{error}"
            )
            return

        try:
            # Parse and re-dump to format
            data = YAMLHandler.from_yaml_string(yaml_content)
            formatted = YAMLHandler.to_yaml_string(data)

            # Replace content
            self.text_editor.delete('1.0', tk.END)
            self.text_editor.insert('1.0', formatted)
            self._update_line_numbers()

            self.status_var.set("YAML formatted")
            self.status_label.config(foreground='green')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to format:\n{e}")

    def load_data(self, data):
        """Load data dict into YAML editor

        Args:
            data: Can be a dict (will be converted to YAML) or a string (used as-is)
        """
        if isinstance(data, dict):
            yaml_content = YAMLHandler.to_yaml_string(data)
        else:
            yaml_content = str(data) if data else ''

        self.text_editor.delete('1.0', tk.END)
        self.text_editor.insert('1.0', yaml_content)
        self.text_editor.edit_modified(False)
        self._update_line_numbers()
        self.status_var.set("")

    def get_data(self):
        """Get raw YAML string from editor"""
        return self.text_editor.get('1.0', tk.END).strip()

    def get_parsed_data(self):
        """Get parsed data dict from editor

        Returns:
            Tuple of (data_dict, error_string)
            If invalid YAML, data_dict is None and error_string contains the error
        """
        yaml_content = self.text_editor.get('1.0', tk.END)
        is_valid, error = YAMLHandler.validate_yaml(yaml_content)

        if is_valid:
            return YAMLHandler.from_yaml_string(yaml_content), None
        else:
            return None, error

    def refresh_from_data(self, data: dict):
        """Refresh editor content from data dict"""
        self.load_data(data)

    def _notify_change(self):
        if self.on_change:
            self.on_change()
