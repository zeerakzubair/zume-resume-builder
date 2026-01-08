"""PDF generation module for Resume Editor"""

import os
import tempfile

from fpdf import FPDF
from fpdf.enums import XPos, YPos


def sanitize(text):
    """Replace special Unicode characters with ASCII equivalents"""
    if not isinstance(text, str):
        text = str(text)
    replacements = {
        '\u2014': '-', '\u2013': '-', '\u2018': "'", '\u2019': "'",
        '\u201c': '"', '\u201d': '"', '\u2022': '-', '\u2026': '...',
    }
    for char, repl in replacements.items():
        text = text.replace(char, repl)
    return text


class ResumePDF(FPDF):
    """PDF generator for resume with customizable settings"""

    def __init__(self, settings=None):
        super().__init__()

        # Default settings
        self.pdf_settings = {
            'colors': {
                'primary': (30, 60, 114),
                'text': (50, 50, 50),
                'secondary': (120, 120, 120),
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

        # Apply custom settings if provided
        if settings:
            if 'colors' in settings:
                self.pdf_settings['colors'].update(settings['colors'])
            if 'fonts' in settings:
                self.pdf_settings['fonts'].update(settings['fonts'])
            if 'layout' in settings:
                self.pdf_settings['layout'].update(settings['layout'])

        # Set margins based on layout setting
        margin_vals = {'compact': 10, 'normal': 12, 'spacious': 15}
        margin = margin_vals.get(self.pdf_settings['layout']['margins'], 12)
        self.set_margins(margin, margin, margin)
        self.set_auto_page_break(auto=True, margin=margin)

        # Store colors for easy access
        self.primary_r, self.primary_g, self.primary_b = self.pdf_settings['colors']['primary']
        self.text_r, self.text_g, self.text_b = self.pdf_settings['colors']['text']
        self.gray_r, self.gray_g, self.gray_b = self.pdf_settings['colors']['secondary']

        # Store font sizes
        self.name_size = self.pdf_settings['fonts']['name_size']
        self.header_size = self.pdf_settings['fonts']['header_size']
        self.body_size = self.pdf_settings['fonts']['body_size']
        self.small_size = self.pdf_settings['fonts']['small_size']

        # Store layout settings
        self.header_align = self.pdf_settings['layout']['header_align']
        self.section_style = self.pdf_settings['layout']['section_style']

    def _get_align(self):
        """Get alignment character for fpdf"""
        align_map = {'left': 'L', 'center': 'C', 'right': 'R'}
        return align_map.get(self.header_align, 'C')

    def _format_section_text(self, text):
        """Format section header text based on style setting"""
        if self.section_style == 'uppercase':
            return text.upper()
        elif self.section_style == 'lowercase':
            return text.lower()
        else:  # titlecase
            return text.title()

    def write_text(self, text, height=4.5):
        self.multi_cell(0, height, sanitize(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def write_bullet(self, text, height=4.2):
        indent = 6
        self.cell(indent, height, "  - ", new_x=XPos.RIGHT, new_y=YPos.TOP)
        available_width = self.w - self.l_margin - self.r_margin - indent
        self.multi_cell(available_width, height, sanitize(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def draw_line(self):
        self.set_draw_color(self.primary_r, self.primary_g, self.primary_b)
        self.set_line_width(0.3)
        y = self.get_y()
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(2)

    def section_header(self, title):
        self.ln(3)
        self.set_font('Helvetica', 'B', self.header_size)
        self.set_text_color(self.primary_r, self.primary_g, self.primary_b)
        formatted_title = self._format_section_text(title)
        self.cell(0, 6, formatted_title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.draw_line()
        self.set_text_color(self.text_r, self.text_g, self.text_b)

    def write_header(self, data):
        p = data.get('personal', {})
        align = self._get_align()

        # Name
        self.set_font('Helvetica', 'B', self.name_size)
        self.set_text_color(self.primary_r, self.primary_g, self.primary_b)
        self.cell(0, 10, p.get('name', ''), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align=align)

        # Headline
        self.set_font('Helvetica', '', self.body_size + 1)
        self.set_text_color(self.gray_r, self.gray_g, self.gray_b)
        self.cell(0, 5, sanitize(p.get('headline', '')), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align=align)

        # Contact info
        self.ln(2)
        self.set_font('Helvetica', '', self.small_size + 1)
        self.set_text_color(self.text_r, self.text_g, self.text_b)
        contact = f"{p.get('location', '')}  |  {p.get('email', '')}  |  {p.get('phone', '')}"
        self.cell(0, 4, contact, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align=align)

        # Links
        linkedin = p.get('linkedin', '').replace('https://', '').replace('http://', '')
        github = p.get('github', '').replace('https://', '').replace('http://', '')
        links = f"{linkedin}  |  {github}"
        self.cell(0, 4, links, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align=align)
        self.ln(1)

    def write_summary(self, summary):
        self.section_header('Professional Summary')
        self.set_font('Helvetica', '', self.body_size)
        self.write_text(summary.strip() if summary else '', 4.5)

    def write_skills(self, skills):
        self.section_header('Technical Skills')

        skill_groups = [
            ('.NET & Backend', ['dotnet_ecosystem', 'backend_and_architecture']),
            ('Cloud & DevOps', ['cloud_and_devops', 'databases']),
            ('Data & AI', ['search_and_data', 'ai_and_intelligent_services']),
            ('Messaging & Media', ['messaging_and_realtime', 'media_and_streaming']),
            ('Frontend & Other', ['frontend_and_ui', 'compliance_and_enterprise', 'professional']),
        ]

        self.set_font('Helvetica', '', self.small_size)

        for group_name, keys in skill_groups:
            all_skills = []
            for key in keys:
                if key in skills:
                    all_skills.extend(skills[key])

            if all_skills:
                self.set_font('Helvetica', 'B', self.small_size)
                self.set_text_color(self.primary_r, self.primary_g, self.primary_b)
                self.cell(32, 4, f"{group_name}:", new_x=XPos.RIGHT, new_y=YPos.TOP)
                self.set_font('Helvetica', '', self.small_size)
                self.set_text_color(self.text_r, self.text_g, self.text_b)
                skills_text = ', '.join(all_skills)
                self.multi_cell(0, 4, sanitize(skills_text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.ln(1)

    def write_experience(self, experience):
        self.section_header('Professional Experience')

        for i, job in enumerate(experience or []):
            self.set_font('Helvetica', 'B', self.body_size + 1)
            self.set_text_color(self.text_r, self.text_g, self.text_b)
            role = job.get('role', '')
            if job.get('client'):
                role += f"  |  Client: {job['client']}"
            self.write_text(role, 5)

            self.set_font('Helvetica', 'I', self.body_size)
            self.set_text_color(self.gray_r, self.gray_g, self.gray_b)
            meta = f"{job.get('company', '')}  |  {job.get('location', '')}  |  {job.get('start_date', '')} - {job.get('end_date', '')}"
            self.write_text(meta, 4)
            self.set_text_color(self.text_r, self.text_g, self.text_b)

            self.set_font('Helvetica', '', self.body_size)
            for h in job.get('highlights', []):
                self.write_bullet(h, 4.2)

            if i < len(experience) - 1:
                self.ln(2)

    def write_projects(self, projects):
        self.section_header('Key Projects')

        for i, proj in enumerate(projects or []):
            self.set_font('Helvetica', 'B', self.body_size)
            self.set_text_color(self.text_r, self.text_g, self.text_b)
            title = proj.get('name', '')
            if proj.get('role'):
                title += f"  |  {proj['role']}"
            if proj.get('duration'):
                title += f"  ({proj['duration']})"
            self.write_text(title, 4.5)

            self.set_font('Helvetica', '', self.small_size)
            for h in proj.get('highlights', []):
                self.write_bullet(h, 3.8)

            if i < len(projects) - 1:
                self.ln(1)

    def write_education(self, education):
        self.section_header('Education')

        for edu in education or []:
            self.set_font('Helvetica', 'B', self.body_size)
            degree = f"{edu.get('degree', '')} in {edu.get('field', '')}" if edu.get('field') else edu.get('degree', '')
            self.write_text(degree, 4.5)

            self.set_font('Helvetica', '', self.body_size)
            self.set_text_color(self.gray_r, self.gray_g, self.gray_b)
            self.write_text(f"{edu.get('institution', '')}  |  {edu.get('location', '')}  |  {edu.get('year', '')}", 4)
            self.set_text_color(self.text_r, self.text_g, self.text_b)

            if edu.get('coursework'):
                self.set_font('Helvetica', 'I', self.small_size)
                courses = ', '.join(edu['coursework'])
                self.write_text(f"Relevant Coursework: {courses}", 3.8)
            self.ln(1)

    def write_certs(self, certs):
        self.section_header('Certifications')
        self.set_font('Helvetica', '', self.body_size)

        for c in certs or []:
            self.write_bullet(f"{c.get('name', '')} - {c.get('issuer', '')} ({c.get('year', '')})", 4)


class PDFGenerator:
    """Wrapper class for PDF generation"""

    @staticmethod
    def generate(data: dict, output_path: str, colors: dict = None, settings: dict = None) -> str:
        """Generate PDF from resume data dictionary

        Args:
            data: Resume data dictionary
            output_path: Path to save PDF
            colors: Optional dict with RGB tuples for 'primary', 'text', 'secondary' (legacy)
            settings: Optional dict with full settings (colors, fonts, layout)
        """
        # Build settings dict
        pdf_settings = {}

        # Use full settings if provided
        if settings:
            pdf_settings = settings
        # Fall back to legacy colors parameter
        elif colors:
            pdf_settings['colors'] = colors

        pdf = ResumePDF(settings=pdf_settings)
        pdf.add_page()

        pdf.write_header(data)
        pdf.write_summary(data.get('summary', ''))
        pdf.write_skills(data.get('skills', {}))
        pdf.write_experience(data.get('experience', []))
        pdf.write_projects(data.get('projects', []))
        pdf.write_education(data.get('education', []))
        pdf.write_certs(data.get('certifications', []))

        pdf.output(output_path)
        return output_path

    @staticmethod
    def generate_preview(data: dict, colors: dict = None, settings: dict = None) -> str:
        """Generate PDF to temp file for preview"""
        temp_path = os.path.join(tempfile.gettempdir(), "resume_preview.pdf")
        return PDFGenerator.generate(data, temp_path, colors=colors, settings=settings)
