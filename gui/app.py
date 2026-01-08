"""Main application window for Resume Editor"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from utils.yaml_handler import YAMLHandler
from utils.pdf_generator import PDFGenerator
from gui.tabs.personal_tab import PersonalInfoTab
from gui.tabs.summary_tab import SummaryTab
from gui.tabs.skills_tab import SkillsTab
from gui.tabs.experience_tab import ExperienceTab
from gui.tabs.projects_tab import ProjectsTab
from gui.tabs.education_tab import EducationTab
from gui.tabs.certifications_tab import CertificationsTab
from gui.tabs.settings_tab import SettingsTab
from gui.tabs.yaml_tab import YAMLTab


class ResumeEditorApp:
    """Main application class for Resume Editor"""

    def __init__(self, root, yaml_path):
        self.root = root
        self.yaml_path = yaml_path
        self.dirty = False

        # Load data
        try:
            self.data = YAMLHandler.load(yaml_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load resume data:\n{e}")
            self.data = {}

        # Configure window
        self.root.title("Zume - Resume Editor")
        self.root.geometry("1100x750")
        self.root.minsize(800, 550)

        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logo.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass  # Icon is optional

        # Create UI
        self._create_menu()
        self._create_main_layout()
        self._create_status_bar()

        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<Control-s>", lambda e: self.save_yaml())
        self.root.bind("<Control-p>", lambda e: self.preview_pdf())

    def _create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Save", command=self.save_yaml, accelerator="Ctrl+S")
        file_menu.add_command(label="Preview PDF", command=self.preview_pdf, accelerator="Ctrl+P")
        file_menu.add_command(label="Export PDF...", command=self.export_pdf)
        file_menu.add_separator()
        file_menu.add_command(label="Restore Version...", command=self._show_restore_dialog)
        file_menu.add_command(label="Cleanup Old Backups", command=self._cleanup_old_backups)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_close)
        menubar.add_cascade(label="File", menu=file_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def _create_main_layout(self):
        """Create main layout with tabs and preview"""
        # Main container using grid for better responsiveness
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)  # Content area expands
        main_frame.rowconfigure(1, weight=0)  # Button bar fixed

        # Paned window for editor/preview split
        paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned.grid(row=0, column=0, sticky='nsew')

        # Left: Notebook with tabs
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=3)

        self.notebook = ttk.Notebook(left_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create tabs
        self.tabs = {}
        self._create_tabs()

        # Right: Preview panel
        right_frame = ttk.LabelFrame(paned, text="Preview", padding=10)
        paned.add(right_frame, weight=1)
        self._create_preview_panel(right_frame)

        # Bottom buttons - fixed at bottom
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, sticky='ew', pady=(10, 0))

        ttk.Button(btn_frame, text="Save", command=self.save_yaml, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Preview", command=self.preview_pdf, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Export PDF", command=self.export_pdf, width=12).pack(side=tk.RIGHT, padx=5)

    def _create_tabs(self):
        """Create all editor tabs"""
        # Using shorter tab names for better fit on small screens
        tab_configs = [
            ('personal', 'Personal', PersonalInfoTab),
            ('summary', 'Summary', SummaryTab),
            ('skills', 'Skills', SkillsTab),
            ('experience', 'Work', ExperienceTab),
            ('projects', 'Projects', ProjectsTab),
            ('education', 'Edu', EducationTab),
            ('certifications', 'Certs', CertificationsTab),
            ('settings', 'Theme', SettingsTab),
        ]

        for key, title, TabClass in tab_configs:
            tab = TabClass(self.notebook, self._on_data_changed)
            self.notebook.add(tab, text=title)
            self.tabs[key] = tab

            # Load data for this tab
            if key == 'summary':
                tab.load_data(self.data.get(key, ''))
            else:
                tab.load_data(self.data.get(key, {}))

        # Add YAML tab with special handling
        yaml_tab = YAMLTab(self.notebook, self._on_data_changed, self._apply_yaml_to_tabs)
        self.notebook.add(yaml_tab, text='YAML')
        self.tabs['yaml_editor'] = yaml_tab

        # Bind tab change to sync YAML editor
        self.notebook.bind('<<NotebookTabChanged>>', self._on_tab_changed)

    def _create_preview_panel(self, parent):
        """Create PDF preview panel"""
        # Instructions
        ttk.Label(
            parent,
            text="Click 'Preview PDF' to generate and view\nyour resume in your default PDF viewer.",
            justify=tk.CENTER
        ).pack(pady=20)

        # Preview button
        ttk.Button(
            parent,
            text="Preview PDF",
            command=self.preview_pdf
        ).pack(pady=10)

        # Last preview info
        self.preview_info_var = tk.StringVar(value="No preview generated yet")
        ttk.Label(parent, textvariable=self.preview_info_var).pack(pady=10)

    def _create_status_bar(self):
        """Create status bar"""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN).pack(
            fill=tk.X, padx=2, pady=2
        )

    def _on_data_changed(self):
        """Called when any data changes"""
        self.dirty = True
        self._update_title()

    def _update_title(self):
        """Update window title to show dirty state"""
        title = "Zume - Resume Editor"
        if self.dirty:
            title += " *"
        self.root.title(title)

    def _collect_all_data(self):
        """Gather data from all tabs (excludes yaml_editor which is just a view)"""
        return {
            'personal': self.tabs['personal'].get_data(),
            'summary': self.tabs['summary'].get_data(),
            'skills': self.tabs['skills'].get_data(),
            'experience': self.tabs['experience'].get_data(),
            'projects': self.tabs['projects'].get_data(),
            'education': self.tabs['education'].get_data(),
            'certifications': self.tabs['certifications'].get_data(),
            'settings': self.tabs['settings'].get_data(),
        }

    def _get_pdf_settings(self):
        """Get all settings for PDF generation from settings tab"""
        return self.tabs['settings'].get_pdf_settings()

    def save_yaml(self):
        """Save data to YAML file"""
        try:
            data = self._collect_all_data()

            # Create backup
            YAMLHandler.backup(self.yaml_path)

            # Save
            YAMLHandler.save(self.yaml_path, data)

            self.dirty = False
            self._update_title()
            self.status_var.set(f"Saved at {datetime.now().strftime('%H:%M:%S')}")
            messagebox.showinfo("Success", "Resume saved successfully!")

        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save:\n{e}")

    def preview_pdf(self):
        """Generate PDF and open in system viewer"""
        try:
            data = self._collect_all_data()
            settings = self._get_pdf_settings()
            preview_path = PDFGenerator.generate_preview(data, settings=settings)

            # Open in default PDF viewer
            os.startfile(preview_path)

            self.preview_info_var.set(f"Preview: {datetime.now().strftime('%H:%M:%S')}")
            self.status_var.set("PDF preview opened")

        except Exception as e:
            messagebox.showerror("Preview Error", f"Failed to generate preview:\n{e}")

    def export_pdf(self):
        """Export PDF to user-selected location"""
        try:
            output_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile="Resume.pdf",
                title="Export Resume PDF"
            )

            if output_path:
                data = self._collect_all_data()
                settings = self._get_pdf_settings()
                PDFGenerator.generate(data, output_path, settings=settings)
                messagebox.showinfo("Export Complete", f"PDF exported to:\n{output_path}")
                self.status_var.set(f"Exported to {os.path.basename(output_path)}")

        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export PDF:\n{e}")

    def _on_close(self):
        """Handle window close"""
        if self.dirty:
            result = messagebox.askyesnocancel(
                "Unsaved Changes",
                "You have unsaved changes. Do you want to save before closing?"
            )
            if result is True:  # Yes
                self.save_yaml()
                self.root.destroy()
            elif result is False:  # No
                self.root.destroy()
            # Cancel - do nothing
        else:
            self.root.destroy()

    def _on_tab_changed(self, event=None):
        """Handle tab change - sync YAML editor when switching to it"""
        current_tab = self.notebook.select()
        tab_id = self.notebook.index(current_tab)
        tab_name = self.notebook.tab(tab_id, 'text')

        if tab_name == 'YAML':
            # Update YAML editor with current form data
            data = self._collect_all_data()
            # Remove yaml_editor key from data (it's not part of resume data)
            if 'yaml_editor' in data:
                del data['yaml_editor']
            self.tabs['yaml_editor'].refresh_from_data(data)

    def _apply_yaml_to_tabs(self, data: dict):
        """Apply parsed YAML data to all form tabs"""
        self.data = data

        # Reload each tab with new data
        for key in ['personal', 'skills', 'experience', 'projects', 'education', 'certifications', 'settings']:
            if key in self.tabs:
                self.tabs[key].load_data(data.get(key, {}))

        # Summary is special (string, not dict)
        if 'summary' in self.tabs:
            self.tabs['summary'].load_data(data.get('summary', ''))

        self.dirty = True
        self._update_title()

    def _show_restore_dialog(self):
        """Show dialog to restore a previous version"""
        versions = YAMLHandler.list_versions(self.yaml_path)

        if not versions:
            messagebox.showinfo(
                "No Versions",
                "No backup versions found.\n\n"
                "Versions are created automatically when you save."
            )
            return

        # Create restore dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Restore Previous Version")
        dialog.geometry("450x350")
        dialog.transient(self.root)
        dialog.grab_set()

        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Title
        ttk.Label(
            dialog,
            text="Select a version to restore:",
            font=('Helvetica', 10, 'bold')
        ).pack(padx=20, pady=(20, 10), anchor=tk.W)

        # Version list frame
        list_frame = ttk.Frame(dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Create version buttons
        for ver in versions:
            ver_frame = ttk.Frame(list_frame)
            ver_frame.pack(fill=tk.X, pady=5)

            ttk.Label(
                ver_frame,
                text=f"Version {ver['version']}",
                font=('Helvetica', 10, 'bold'),
                width=12
            ).pack(side=tk.LEFT)

            ttk.Label(
                ver_frame,
                text=f"{ver['modified_str']} ({ver['modified_full']})",
                foreground='gray'
            ).pack(side=tk.LEFT, padx=10)

            ttk.Button(
                ver_frame,
                text="Restore",
                command=lambda v=ver['version'], d=dialog: self._restore_version(v, d)
            ).pack(side=tk.RIGHT)

        # Warning
        warning_frame = ttk.Frame(dialog)
        warning_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(
            warning_frame,
            text="Warning: ",
            foreground='red',
            font=('Helvetica', 9, 'bold')
        ).pack(side=tk.LEFT)

        ttk.Label(
            warning_frame,
            text="Restoring will backup current data first, then load the selected version.",
            foreground='gray',
            wraplength=350
        ).pack(side=tk.LEFT)

        # Cancel button
        ttk.Button(
            dialog,
            text="Cancel",
            command=dialog.destroy
        ).pack(pady=(0, 20))

    def _restore_version(self, version: int, dialog: tk.Toplevel):
        """Restore a specific version"""
        result = messagebox.askyesno(
            "Confirm Restore",
            f"Restore to version {version}?\n\n"
            "Your current data will be backed up first."
        )

        if result:
            success = YAMLHandler.restore_version(self.yaml_path, version)

            if success:
                # Reload data
                self.data = YAMLHandler.load(self.yaml_path)
                self._apply_yaml_to_tabs(self.data)
                self.dirty = False
                self._update_title()

                dialog.destroy()
                messagebox.showinfo("Success", f"Restored to version {version}!")
                self.status_var.set(f"Restored version {version}")
            else:
                messagebox.showerror("Error", "Failed to restore version.")

    def _cleanup_old_backups(self):
        """Remove old timestamped backup files"""
        removed = YAMLHandler.cleanup_old_backups(self.yaml_path)

        if removed > 0:
            messagebox.showinfo(
                "Cleanup Complete",
                f"Removed {removed} old backup file(s).\n\n"
                "The new rolling backup system (v1, v2, v3) is now in use."
            )
        else:
            messagebox.showinfo(
                "Cleanup Complete",
                "No old backup files found."
            )

    def _show_about(self):
        """Show about dialog"""
        messagebox.showinfo(
            "About Zume",
            "Zume v1.0\n"
            "YAML-powered Resume Editor\n\n"
            "A GUI + CLI application for editing resumes in YAML format "
            "and generating professional PDFs.\n\n"
            "Features:\n"
            "- Form-based and raw YAML editing\n"
            "- Command-line PDF generation\n"
            "- Rolling backup system (3 versions)\n"
            "- Customizable PDF themes\n\n"
            "Author: Zeerak Zubair\n"
            "Email: zubairzeerak@gmail.com\n"
            "GitHub: github.com/zeerakzubair/zume\n\n"
            "Licensed under MIT License."
        )
