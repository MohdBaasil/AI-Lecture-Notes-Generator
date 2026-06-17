"""
PDF Generation Module
Creates downloadable PDF files from lecture notes
"""
import logging
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generate PDF documents from lecture notes"""
    
    def __init__(self, output_folder='./output'):
        """
        Initialize PDF generator
        
        Args:
            output_folder (str): Folder to save generated PDFs
        """
        self.output_folder = output_folder
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        logger.info(f"PDF Generator initialized with output folder: {output_folder}")
    
    def create_lecture_notes_pdf(self, title, transcription, summary, output_filename=None):
        """
        Create a PDF with lecture notes including transcription and summary
        
        Args:
            title (str): Title of the lecture
            transcription (str): Full transcribed text
            summary (str): Summarized text
            output_filename (str): Name for output file (auto-generated if None)
            
        Returns:
            str: Path to generated PDF
        """
        try:
            if not output_filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_filename = f"lecture_notes_{timestamp}.pdf"
            
            output_path = os.path.join(self.output_folder, output_filename)
            
            logger.info(f"Creating PDF: {output_path}")
            
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.75*inch,
                bottomMargin=0.75*inch
            )
            
            # Container for PDF elements
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            
            # Custom title style
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            # Custom heading style
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#333333'),
                spaceAfter=10,
                spaceBefore=10,
                fontName='Helvetica-Bold'
            )
            
            # Custom body style
            body_style = ParagraphStyle(
                'CustomBody',
                parent=styles['BodyText'],
                fontSize=11,
                alignment=TA_JUSTIFY,
                spaceAfter=8,
                leading=14
            )
            
            # Custom bullet style for bulleted lists and markdown formatting
            bullet_style = ParagraphStyle(
                'CustomBullet',
                parent=styles['Normal'],
                fontSize=11,
                leftIndent=20,
                firstLineIndent=-10,
                spaceAfter=6,
                leading=14,
                fontName='Helvetica'
            )
            
            # Add title
            elements.append(Paragraph(title, title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Add metadata
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            metadata_text = f"Generated on {timestamp} by AI Lecture Notes Generator"
            metadata_style = ParagraphStyle(
                'Metadata',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
            elements.append(Paragraph(metadata_text, metadata_style))
            elements.append(Spacer(1, 0.25*inch))
            
            # Add divider line
            elements.append(self._create_divider())
            elements.append(Spacer(1, 0.2*inch))
            
            # Add summary section (only if summary is provided and not empty)
            if summary and len(summary.strip()) > 0:
                elements.append(Paragraph("Summary", heading_style))
                
                # Parse and render formatted summary text (including bullet lists)
                summary_flowables = self._parse_formatted_text(summary, body_style, bullet_style)
                elements.extend(summary_flowables)
                
                elements.append(Spacer(1, 0.3*inch))
                elements.append(self._create_divider())
                elements.append(Spacer(1, 0.2*inch))
            
            # Add full transcription section
            elements.append(Paragraph("Full Transcription", heading_style))
            
            # Parse and render formatted transcription text
            transcription_flowables = self._parse_formatted_text(transcription, body_style, bullet_style)
            elements.extend(transcription_flowables)
            
            # Build PDF
            doc.build(elements)
            logger.info(f"PDF created successfully: {output_path}")
            
            return output_path
        
        except Exception as e:
            logger.error(f"Error creating PDF: {str(e)}")
            raise
    
    def create_summary_pdf(self, title, summary, output_filename=None):
        """
        Create a concise PDF with only the summary
        
        Args:
            title (str): Title of the lecture
            summary (str): Summarized text
            output_filename (str): Name for output file (auto-generated if None)
            
        Returns:
            str: Path to generated PDF
        """
        try:
            if not output_filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_filename = f"summary_{timestamp}.pdf"
            
            output_path = os.path.join(self.output_folder, output_filename)
            
            logger.info(f"Creating summary PDF: {output_path}")
            
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.75*inch,
                bottomMargin=0.75*inch
            )
            
            # Container for PDF elements
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=22,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            body_style = ParagraphStyle(
                'CustomBody',
                parent=styles['BodyText'],
                fontSize=11,
                alignment=TA_JUSTIFY,
                spaceAfter=8,
                leading=14
            )
            
            # Custom bullet style
            bullet_style = ParagraphStyle(
                'CustomBullet',
                parent=styles['Normal'],
                fontSize=11,
                leftIndent=20,
                firstLineIndent=-10,
                spaceAfter=6,
                leading=14,
                fontName='Helvetica'
            )
            
            # Add title
            elements.append(Paragraph(title, title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Add metadata
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            metadata_text = f"Generated on {timestamp}"
            metadata_style = ParagraphStyle(
                'Metadata',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
            elements.append(Paragraph(metadata_text, metadata_style))
            elements.append(Spacer(1, 0.25*inch))
            
            # Add divider
            elements.append(self._create_divider())
            elements.append(Spacer(1, 0.2*inch))
            
            # Add summary (parsed line-by-line to preserve bullets)
            summary_flowables = self._parse_formatted_text(summary, body_style, bullet_style)
            elements.extend(summary_flowables)
            
            # Build PDF
            doc.build(elements)
            logger.info(f"Summary PDF created successfully: {output_path}")
            
            return output_path
        
        except Exception as e:
            logger.error(f"Error creating summary PDF: {str(e)}")
            raise

    def _parse_formatted_text(self, text, body_style, bullet_style, chunk_size=100):
        """
        Parse text containing line breaks and list items, returning a list of flowables.
        """
        flowables = []
        if not text:
            return flowables
            
        lines = text.split('\n')
        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
                
            # Check if this line is a bullet point
            if line_str.startswith(('-', '*')):
                content = line_str.lstrip('-* \t')
                flowables.append(Paragraph(f"&bull; {content}", bullet_style))
            elif line_str.startswith(tuple(f"{i}." for i in range(1, 10))):
                # Numbered list
                parts = line_str.split('.', 1)
                num = parts[0].strip()
                content = parts[1].strip()
                flowables.append(Paragraph(f"{num}. {content}", bullet_style))
            else:
                # Regular paragraph. If it's too long, split it using the standard wrap_text logic
                sub_chunks = self._wrap_text(line_str, chunk_size)
                for chunk in sub_chunks:
                    flowables.append(Paragraph(chunk, body_style))
                    
        return flowables
    
    def _wrap_text(self, text, chunk_size=100):
        """
        Wrap text into manageable chunks
        
        Args:
            text (str): Text to wrap
            chunk_size (int): Size of each chunk in words
            
        Returns:
            list: List of text chunks
        """
        words = text.split()
        chunks = []
        current_chunk = []
        
        for word in words:
            current_chunk.append(word)
            if len(current_chunk) >= chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks if chunks else [text]
    
    def _create_divider(self):
        """Create a visual divider line"""
        table = Table([[''], ], colWidths=[7.5*inch])
        table.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1, colors.HexColor('#cccccc')),
        ]))
        return table


# Create singleton instance
# Use absolute path to output folder (relative to backend directory)
backend_dir = os.path.dirname(os.path.abspath(__file__))
output_folder = os.path.join(backend_dir, '..', 'output')
output_folder = os.path.abspath(output_folder)
pdf_generator = PDFGenerator(output_folder=output_folder)


def generate_full_notes(title, transcription, summary, filename=None):
    """Convenience function to generate full lecture notes PDF"""
    return pdf_generator.create_lecture_notes_pdf(title, transcription, summary, filename)


def generate_summary_only(title, summary, filename=None):
    """Convenience function to generate summary-only PDF"""
    return pdf_generator.create_summary_pdf(title, summary, filename)


def set_output_folder(folder_path):
    """Set output folder for PDFs"""
    global pdf_generator
    pdf_generator = PDFGenerator(output_folder=folder_path)
