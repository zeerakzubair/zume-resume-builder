#!/usr/bin/env python3
"""Resume Editor - Main Entry Point

A GUI application for editing resume data stored in YAML format
and generating PDF output.

Usage:
    python resume_editor.py [yaml_file]

If no yaml_file is specified, defaults to resume.yaml in the same directory.
"""

import os
import sys
import tkinter as tk

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import ResumeEditorApp


def main():
    # Determine YAML file path
    if len(sys.argv) > 1:
        yaml_path = sys.argv[1]
    else:
        yaml_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resume.yaml")

    # Check if file exists
    if not os.path.exists(yaml_path):
        print(f"Error: File not found: {yaml_path}")
        sys.exit(1)

    # Create and run application
    root = tk.Tk()

    # Set icon if available (optional)
    try:
        # You can add an icon file if desired
        pass
    except:
        pass

    app = ResumeEditorApp(root, yaml_path)
    root.mainloop()


if __name__ == "__main__":
    main()
