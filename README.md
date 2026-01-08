<p align="center">
  <img src="logo.svg" alt="Zume Logo" width="120" height="120">
</p>

<h1 align="center">Zume</h1>

<p align="center">
  <strong>YAML-powered Resume Editor with PDF Generation</strong><br>
  Edit resumes with a GUI or command line. Export beautiful PDFs.
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#building-the-exe">Build EXE</a> •
  <a href="#support">Support</a>
</p>

---

## Features

- **Dual Mode**: GUI application + command-line tool
- **Form-based Editing**: Edit all resume sections through an intuitive tabbed interface
- **Raw YAML Editor**: Power users can directly edit the YAML with syntax validation
- **Customizable Themes**: 5 pre-made themes or create custom color schemes
- **PDF Preview & Export**: Generate professional PDFs with live preview
- **Version History**: Rolling backup system (3 versions) with restore capability
- **LLM-Friendly**: YAML format works great with ChatGPT, Claude, and other AIs
- **Portable**: Standalone Windows EXE - no installation required

## Why YAML?

- **Human-readable**: Easy to understand and edit in any text editor
- **Version control friendly**: Clean diffs make it perfect for git tracking
- **AI-powered**: Ask ChatGPT or Claude to write your resume in YAML format!

Example prompt:
> "Write my resume in YAML format with sections for personal info, summary, skills, experience, projects, education, and certifications"

## Installation

### Option 1: Download EXE (Windows)

1. Download `Zume.exe` from the [Releases](../../releases) page
2. Run the executable - no installation needed
3. The app will create a `resume.yaml` file in the same directory

### Option 2: Run from Source

```bash
# Clone the repository
git clone https://github.com/zeerakzubair/zume.git
cd zume

# Install dependencies
pip install -r requirements.txt

# Run GUI
python resume_editor.py

# Or use CLI
python zume_cli.py resume.yaml -o MyResume.pdf
```

**Requirements:**
- Python 3.8+
- PyYAML
- fpdf2

## Usage

### GUI Mode

```bash
python resume_editor.py              # Opens GUI with default resume.yaml
python resume_editor.py myfile.yaml  # Opens GUI with specified file
```

1. **Edit your resume** using the form tabs (Personal, Summary, Skills, Work, Projects, Edu, Certs)
2. **Customize appearance** in the Theme tab - colors, fonts, and layout options
3. **Preview your PDF** to see changes in real-time
4. **Export** your resume to PDF when ready

**Keyboard Shortcuts:**
- `Ctrl+S` - Save
- `Ctrl+P` - Preview PDF

### Command Line Mode

```bash
python zume_cli.py resume.yaml                    # Generate PDF (same name as YAML)
python zume_cli.py resume.yaml -o output.pdf      # Specify output filename
python zume_cli.py resume.yaml --preview          # Generate and open in viewer
```

Perfect for:
- Automation and scripts
- CI/CD pipelines
- Quick PDF generation without opening GUI

### YAML Tab (GUI)

For advanced users, the YAML tab allows direct editing:
- **Validate**: Check YAML syntax for errors
- **Apply to Forms**: Push YAML changes to form tabs
- **Format**: Auto-format and clean up YAML

## Customization

### Themes

Choose from pre-made themes or customize:
- Professional Blue
- Modern Dark
- Elegant Green
- Classic Black
- Corporate Red

### Layout Options

- Header alignment (left, center, right)
- Section title style (uppercase, title case, normal)
- Margins (compact, normal, wide)
- Font sizes for name, headers, body, and small text

## Building the EXE

The EXE is not included in the repository - you build it yourself from source.

**Requirements:**
- Python 3.8+ with dependencies installed
- PyInstaller (`pip install pyinstaller`)

**Build steps (Windows):**

```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install pyinstaller

# 2. Run the build script
build.bat
```

The executable will be created at `dist/Zume.exe` (~16MB).

**Build configuration files:**
- `resume_editor.spec` - PyInstaller configuration
- `version_info.txt` - Windows EXE metadata (shown in file properties)

## Project Structure

```
zume/
├── resume_editor.py     # GUI entry point
├── zume_cli.py          # CLI entry point
├── resume.yaml          # Resume data (YAML format)
├── requirements.txt     # Python dependencies
├── logo.svg             # Zume logo
├── gui/
│   ├── app.py          # Main application window
│   └── tabs/           # Tab modules (personal, skills, etc.)
├── utils/
│   ├── yaml_handler.py # YAML loading/saving with versioning
│   └── pdf_generator.py # PDF generation
├── build.bat           # Windows build script
├── resume_editor.spec  # PyInstaller configuration
└── version_info.txt    # Windows EXE metadata
```

## Support

If you find Zume helpful, consider supporting the project:

<a href="https://www.buymeacoffee.com/zeerakzubair" target="_blank">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="50">
</a>

Or give the repo a star on GitHub!

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Author

**Zeerak Zubair**
- Email: zubairzeerak@gmail.com
- GitHub: [@zeerakzubair](https://github.com/zeerakzubair)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

<p align="center">
  Made with Python and Tkinter<br>
  <sub>Zume - Your resume, your way</sub>
</p>
