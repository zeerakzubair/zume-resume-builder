"""Settings tab for theme and customization"""

import tkinter as tk
from tkinter import ttk, colorchooser


class SettingsTab(ttk.Frame):
    """Tab for editing theme, fonts, and layout settings"""

    # Predefined themes
    THEMES = {
        'professional_blue': {
            'name': 'Professional Blue',
            'colors': {
                'primary': '#1e3c72',
                'text': '#323232',
                'secondary': '#787878',
            },
            'description': 'Classic professional look with navy blue accents'
        },
        'modern_dark': {
            'name': 'Modern Dark',
            'colors': {
                'primary': '#2d3436',
                'text': '#2d3436',
                'secondary': '#636e72',
            },
            'description': 'Sleek modern style with dark gray tones'
        },
        'elegant_green': {
            'name': 'Elegant Green',
            'colors': {
                'primary': '#1e5631',
                'text': '#2c3e50',
                'secondary': '#7f8c8d',
            },
            'description': 'Sophisticated green theme for a unique look'
        },
        'classic_black': {
            'name': 'Classic Black',
            'colors': {
                'primary': '#000000',
                'text': '#1a1a1a',
                'secondary': '#666666',
            },
            'description': 'Traditional black and white for maximum ATS compatibility'
        },
        'corporate_red': {
            'name': 'Corporate Red',
            'colors': {
                'primary': '#8b0000',
                'text': '#333333',
                'secondary': '#777777',
            },
            'description': 'Bold professional style with deep red accents'
        },
    }

    DEFAULT_SETTINGS = {
        'theme': 'professional_blue',
        'colors': {
            'primary': '#1e3c72',
            'text': '#323232',
            'secondary': '#787878',
        },
        'fonts': {
            'name_size': 22,
            'header_size': 11,
            'body_size': 9,
            'small_size': 8,
        },
        'layout': {
            'header_align': 'center',
            'section_style': 'uppercase',
            'margins': 'normal',
        }
    }

    def __init__(self, parent, on_change=None):
        super().__init__(parent, padding=10)
        self.on_change = on_change
        self.settings = self._deep_copy(self.DEFAULT_SETTINGS)
        self.color_buttons = {}
        self._create_widgets()

    def _deep_copy(self, d):
        """Deep copy a nested dictionary"""
        if isinstance(d, dict):
            return {k: self._deep_copy(v) for k, v in d.items()}
        return d

    def _create_widgets(self):
        # Create scrollable frame
        canvas = tk.Canvas(self, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Bind mouse wheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Title
        ttk.Label(
            self.scrollable_frame,
            text="Theme & Layout Settings",
            font=('Helvetica', 12, 'bold')
        ).pack(anchor=tk.W, pady=(0, 15))

        # === THEME SELECTION ===
        self._create_theme_section()

        # === COLOR CUSTOMIZATION ===
        self._create_color_section()

        # === FONT SETTINGS ===
        self._create_font_section()

        # === LAYOUT SETTINGS ===
        self._create_layout_section()

        # === LIVE PREVIEW ===
        self._create_preview_section()

        # === RESET BUTTON ===
        btn_frame = ttk.Frame(self.scrollable_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 10))

        ttk.Button(
            btn_frame,
            text="Reset All to Defaults",
            command=self._reset_all
        ).pack(side=tk.LEFT)

    def _create_theme_section(self):
        """Create theme selection section"""
        theme_frame = ttk.LabelFrame(self.scrollable_frame, text="Quick Themes", padding=10)
        theme_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            theme_frame,
            text="Select a pre-made theme or customize colors below:",
            foreground='gray'
        ).pack(anchor=tk.W, pady=(0, 10))

        # Theme buttons in a grid
        themes_grid = ttk.Frame(theme_frame)
        themes_grid.pack(fill=tk.X)

        row = 0
        col = 0
        for theme_key, theme_data in self.THEMES.items():
            theme_btn_frame = ttk.Frame(themes_grid)
            theme_btn_frame.grid(row=row, column=col, padx=5, pady=5, sticky='w')

            # Color preview squares
            preview_frame = ttk.Frame(theme_btn_frame)
            preview_frame.pack(side=tk.LEFT, padx=(0, 5))

            colors = theme_data['colors']
            for i, (ckey, cval) in enumerate(colors.items()):
                sq = tk.Canvas(preview_frame, width=12, height=12, highlightthickness=1)
                sq.create_rectangle(0, 0, 12, 12, fill=cval, outline='gray')
                sq.pack(side=tk.LEFT, padx=1)

            # Theme button
            btn = ttk.Button(
                theme_btn_frame,
                text=theme_data['name'],
                width=15,
                command=lambda k=theme_key: self._apply_theme(k)
            )
            btn.pack(side=tk.LEFT)

            col += 1
            if col > 1:
                col = 0
                row += 1

    def _create_color_section(self):
        """Create color customization section"""
        colors_frame = ttk.LabelFrame(self.scrollable_frame, text="Custom Colors", padding=10)
        colors_frame.pack(fill=tk.X, pady=(0, 10))

        color_configs = [
            ('primary', 'Primary Color', 'Headers, section titles, name, accents'),
            ('text', 'Text Color', 'Main body text content'),
            ('secondary', 'Secondary Color', 'Dates, locations, metadata'),
        ]

        for key, label, description in color_configs:
            row_frame = ttk.Frame(colors_frame)
            row_frame.pack(fill=tk.X, pady=5)

            ttk.Label(row_frame, text=label, width=15).pack(side=tk.LEFT)

            # Color button
            color_btn = tk.Button(
                row_frame,
                width=6,
                bg=self.settings['colors'][key],
                relief=tk.RAISED,
                command=lambda k=key: self._choose_color(k)
            )
            color_btn.pack(side=tk.LEFT, padx=5)
            self.color_buttons[key] = color_btn

            # Hex value
            hex_var = tk.StringVar(value=self.settings['colors'][key])
            hex_entry = ttk.Entry(row_frame, textvariable=hex_var, width=10)
            hex_entry.pack(side=tk.LEFT, padx=5)
            hex_entry.bind('<Return>', lambda e, k=key, v=hex_var: self._set_color_from_hex(k, v))
            setattr(self, f'{key}_hex_var', hex_var)

            ttk.Label(row_frame, text=description, foreground='gray').pack(side=tk.LEFT, padx=10)

    def _create_font_section(self):
        """Create font settings section"""
        font_frame = ttk.LabelFrame(self.scrollable_frame, text="Font Sizes", padding=10)
        font_frame.pack(fill=tk.X, pady=(0, 10))

        font_configs = [
            ('name_size', 'Name Size', 16, 28, 'Your name at the top'),
            ('header_size', 'Section Headers', 9, 14, 'Section titles like "Experience"'),
            ('body_size', 'Body Text', 8, 12, 'Main content text'),
            ('small_size', 'Small Text', 7, 10, 'Bullet points, details'),
        ]

        for key, label, min_val, max_val, description in font_configs:
            row_frame = ttk.Frame(font_frame)
            row_frame.pack(fill=tk.X, pady=5)

            ttk.Label(row_frame, text=label, width=15).pack(side=tk.LEFT)

            # Spinbox for font size
            var = tk.IntVar(value=self.settings['fonts'][key])
            spinbox = ttk.Spinbox(
                row_frame,
                from_=min_val,
                to=max_val,
                width=5,
                textvariable=var,
                command=lambda k=key, v=var: self._update_font(k, v)
            )
            spinbox.pack(side=tk.LEFT, padx=5)
            spinbox.bind('<Return>', lambda e, k=key, v=var: self._update_font(k, v))
            setattr(self, f'{key}_var', var)

            ttk.Label(row_frame, text=f"pt  ({min_val}-{max_val})", width=10).pack(side=tk.LEFT)
            ttk.Label(row_frame, text=description, foreground='gray').pack(side=tk.LEFT, padx=10)

    def _create_layout_section(self):
        """Create layout settings section"""
        layout_frame = ttk.LabelFrame(self.scrollable_frame, text="Layout Options", padding=10)
        layout_frame.pack(fill=tk.X, pady=(0, 10))

        # Header alignment
        align_frame = ttk.Frame(layout_frame)
        align_frame.pack(fill=tk.X, pady=5)

        ttk.Label(align_frame, text="Header Align", width=15).pack(side=tk.LEFT)

        self.header_align_var = tk.StringVar(value=self.settings['layout']['header_align'])
        for align in ['left', 'center', 'right']:
            rb = ttk.Radiobutton(
                align_frame,
                text=align.title(),
                value=align,
                variable=self.header_align_var,
                command=self._on_layout_change
            )
            rb.pack(side=tk.LEFT, padx=10)

        ttk.Label(align_frame, text="Name and contact info alignment", foreground='gray').pack(side=tk.LEFT, padx=20)

        # Section header style
        style_frame = ttk.Frame(layout_frame)
        style_frame.pack(fill=tk.X, pady=5)

        ttk.Label(style_frame, text="Section Style", width=15).pack(side=tk.LEFT)

        self.section_style_var = tk.StringVar(value=self.settings['layout']['section_style'])
        for style in ['uppercase', 'titlecase', 'lowercase']:
            rb = ttk.Radiobutton(
                style_frame,
                text=style.title(),
                value=style,
                variable=self.section_style_var,
                command=self._on_layout_change
            )
            rb.pack(side=tk.LEFT, padx=10)

        ttk.Label(style_frame, text="Section header text style", foreground='gray').pack(side=tk.LEFT, padx=20)

        # Margins
        margin_frame = ttk.Frame(layout_frame)
        margin_frame.pack(fill=tk.X, pady=5)

        ttk.Label(margin_frame, text="Margins", width=15).pack(side=tk.LEFT)

        self.margins_var = tk.StringVar(value=self.settings['layout']['margins'])
        margin_options = [
            ('compact', 'Compact (10mm)'),
            ('normal', 'Normal (12mm)'),
            ('spacious', 'Spacious (15mm)'),
        ]
        for value, text in margin_options:
            rb = ttk.Radiobutton(
                margin_frame,
                text=text,
                value=value,
                variable=self.margins_var,
                command=self._on_layout_change
            )
            rb.pack(side=tk.LEFT, padx=10)

    def _create_preview_section(self):
        """Create live preview section"""
        preview_frame = ttk.LabelFrame(self.scrollable_frame, text="Live Preview", padding=10)
        preview_frame.pack(fill=tk.X, pady=(0, 10))

        self.preview_canvas = tk.Canvas(preview_frame, height=200, bg='white', relief=tk.SUNKEN)
        self.preview_canvas.pack(fill=tk.X, pady=5)

        ttk.Label(
            preview_frame,
            text="This preview shows how your settings will appear in the PDF",
            foreground='gray'
        ).pack(anchor=tk.W)

        self._update_preview()

    def _apply_theme(self, theme_key):
        """Apply a predefined theme"""
        theme = self.THEMES.get(theme_key)
        if theme:
            self.settings['theme'] = theme_key
            self.settings['colors'] = self._deep_copy(theme['colors'])

            # Update color buttons and hex values
            for key in self.settings['colors']:
                color = self.settings['colors'][key]
                self.color_buttons[key].config(bg=color)
                getattr(self, f'{key}_hex_var').set(color)

            self._update_preview()
            self._notify_change()

    def _choose_color(self, key):
        """Open color chooser dialog"""
        current = self.settings['colors'][key]
        result = colorchooser.askcolor(color=current, title=f"Choose {key.title()} Color")

        if result[1]:
            self.settings['colors'][key] = result[1]
            self.settings['theme'] = 'custom'
            self.color_buttons[key].config(bg=result[1])
            getattr(self, f'{key}_hex_var').set(result[1])
            self._update_preview()
            self._notify_change()

    def _set_color_from_hex(self, key, var):
        """Set color from hex entry"""
        hex_val = var.get().strip()
        if not hex_val.startswith('#'):
            hex_val = '#' + hex_val

        # Validate hex color
        if len(hex_val) == 7:
            try:
                int(hex_val[1:], 16)
                self.settings['colors'][key] = hex_val
                self.settings['theme'] = 'custom'
                self.color_buttons[key].config(bg=hex_val)
                self._update_preview()
                self._notify_change()
            except ValueError:
                pass

    def _update_font(self, key, var):
        """Update font size setting"""
        try:
            self.settings['fonts'][key] = var.get()
            self._update_preview()
            self._notify_change()
        except:
            pass

    def _on_layout_change(self):
        """Handle layout option changes"""
        self.settings['layout']['header_align'] = self.header_align_var.get()
        self.settings['layout']['section_style'] = self.section_style_var.get()
        self.settings['layout']['margins'] = self.margins_var.get()
        self._update_preview()
        self._notify_change()

    def _update_preview(self):
        """Update the preview canvas"""
        self.preview_canvas.delete('all')

        colors = self.settings['colors']
        fonts = self.settings['fonts']
        layout = self.settings['layout']

        # Get alignment
        align = layout['header_align']
        if align == 'left':
            anchor = tk.W
            x = 20
        elif align == 'right':
            anchor = tk.E
            x = 380
        else:
            anchor = tk.CENTER
            x = 200

        # Draw name
        self.preview_canvas.create_text(
            x, 20,
            text="ZEERAK ZUBAIR",
            anchor=anchor,
            fill=colors['primary'],
            font=('Helvetica', fonts['name_size'] - 8, 'bold')
        )

        # Draw headline
        self.preview_canvas.create_text(
            x, 45,
            text="Senior .NET Engineer | Cloud-Native Architecture",
            anchor=anchor,
            fill=colors['secondary'],
            font=('Helvetica', fonts['body_size'])
        )

        # Draw contact
        self.preview_canvas.create_text(
            x, 65,
            text="Karachi, Pakistan | zubairzeerak@gmail.com | +92 348 2243992",
            anchor=anchor,
            fill=colors['text'],
            font=('Helvetica', fonts['small_size'])
        )

        # Section header
        section_text = "Professional Experience"
        if layout['section_style'] == 'uppercase':
            section_text = section_text.upper()
        elif layout['section_style'] == 'lowercase':
            section_text = section_text.lower()
        else:
            section_text = section_text.title()

        self.preview_canvas.create_text(
            20, 95,
            text=section_text,
            anchor=tk.W,
            fill=colors['primary'],
            font=('Helvetica', fonts['header_size'] - 2, 'bold')
        )

        # Draw line under section
        self.preview_canvas.create_line(
            20, 110, 380, 110,
            fill=colors['primary'],
            width=1
        )

        # Job title
        self.preview_canvas.create_text(
            20, 125,
            text="Senior Software Engineer",
            anchor=tk.W,
            fill=colors['text'],
            font=('Helvetica', fonts['body_size'], 'bold')
        )

        # Company info
        self.preview_canvas.create_text(
            20, 142,
            text="Ability Pvt. Ltd. | Remote | 2024 - Present",
            anchor=tk.W,
            fill=colors['secondary'],
            font=('Helvetica', fonts['small_size'], 'italic')
        )

        # Bullet point
        self.preview_canvas.create_text(
            20, 162,
            text="  - Architected enterprise backend systems using ASP.NET Core 8...",
            anchor=tk.W,
            fill=colors['text'],
            font=('Helvetica', fonts['small_size'])
        )

        # Margin indicator
        margin_vals = {'compact': 10, 'normal': 12, 'spacious': 15}
        margin = margin_vals.get(layout['margins'], 12)
        self.preview_canvas.create_text(
            380, 185,
            text=f"Margins: {margin}mm",
            anchor=tk.E,
            fill='gray',
            font=('Helvetica', 8)
        )

    def _reset_all(self):
        """Reset all settings to defaults"""
        self.settings = self._deep_copy(self.DEFAULT_SETTINGS)

        # Update UI
        for key in self.settings['colors']:
            color = self.settings['colors'][key]
            self.color_buttons[key].config(bg=color)
            getattr(self, f'{key}_hex_var').set(color)

        for key in self.settings['fonts']:
            getattr(self, f'{key}_var').set(self.settings['fonts'][key])

        self.header_align_var.set(self.settings['layout']['header_align'])
        self.section_style_var.set(self.settings['layout']['section_style'])
        self.margins_var.set(self.settings['layout']['margins'])

        self._update_preview()
        self._notify_change()

    def _hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def load_data(self, data):
        """Load settings data"""
        if not data:
            return

        # Load colors
        if 'colors' in data:
            for key in self.settings['colors']:
                if key in data['colors']:
                    self.settings['colors'][key] = data['colors'][key]
                    self.color_buttons[key].config(bg=data['colors'][key])
                    getattr(self, f'{key}_hex_var').set(data['colors'][key])

        # Load fonts
        if 'fonts' in data:
            for key in self.settings['fonts']:
                if key in data['fonts']:
                    self.settings['fonts'][key] = data['fonts'][key]
                    getattr(self, f'{key}_var').set(data['fonts'][key])

        # Load layout
        if 'layout' in data:
            if 'header_align' in data['layout']:
                self.settings['layout']['header_align'] = data['layout']['header_align']
                self.header_align_var.set(data['layout']['header_align'])
            if 'section_style' in data['layout']:
                self.settings['layout']['section_style'] = data['layout']['section_style']
                self.section_style_var.set(data['layout']['section_style'])
            if 'margins' in data['layout']:
                self.settings['layout']['margins'] = data['layout']['margins']
                self.margins_var.set(data['layout']['margins'])

        # Load theme
        if 'theme' in data:
            self.settings['theme'] = data['theme']

        self._update_preview()

    def get_data(self):
        """Get settings data for saving"""
        return self._deep_copy(self.settings)

    def get_pdf_settings(self):
        """Get settings formatted for PDF generator"""
        return {
            'colors': {
                'primary': self._hex_to_rgb(self.settings['colors']['primary']),
                'text': self._hex_to_rgb(self.settings['colors']['text']),
                'secondary': self._hex_to_rgb(self.settings['colors']['secondary']),
            },
            'fonts': self._deep_copy(self.settings['fonts']),
            'layout': self._deep_copy(self.settings['layout']),
        }

    def get_colors_rgb(self):
        """Get colors as RGB tuples (for backward compatibility)"""
        return {
            'primary': self._hex_to_rgb(self.settings['colors']['primary']),
            'text': self._hex_to_rgb(self.settings['colors']['text']),
            'secondary': self._hex_to_rgb(self.settings['colors']['secondary']),
        }

    def _notify_change(self):
        if self.on_change:
            self.on_change()
