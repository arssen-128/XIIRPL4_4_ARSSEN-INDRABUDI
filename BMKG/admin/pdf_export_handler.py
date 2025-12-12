#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Export Handler untuk BMKG Admin Dashboard
Membuat laporan PDF lengkap dengan semua data analytics
"""

import os
import logging
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.platypus import Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

logger = logging.getLogger(__name__)

class PDFExportHandler:
    """Handler untuk membuat PDF report lengkap"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        # Simpan path logo sebagai instance variable untuk akses mudah
        self.logo_path = self._find_logo_path()
    
    def _find_logo_path(self):
        """Find logo path dan return absolute path"""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # Prioritas: static/Image/logo/logo.png (path yang benar)
        logo_paths = [
            os.path.join(base_dir, 'static', 'Image', 'logo', 'logo.png'),  # Path utama
            os.path.join(base_dir, 'static', 'images', 'logo', 'logo.png'),
            os.path.join(os.path.dirname(base_dir), 'static', 'Image', 'logo', 'logo.png'),
            os.path.join(os.path.dirname(base_dir), 'static', 'images', 'logo', 'logo.png'),
        ]
        
        for path in logo_paths:
            abs_path = os.path.abspath(os.path.normpath(path))
            if os.path.exists(abs_path) and os.path.isfile(abs_path) and os.path.getsize(abs_path) > 0:
                logger.info(f"Logo path found: {abs_path}")
                return abs_path
        
        logger.warning(f"Logo not found. Checked paths: {logo_paths}")
        return None
    
    def setup_custom_styles(self):
        """Setup custom styles untuk PDF"""
        # Institution style
        self.institution_style = ParagraphStyle(
            'Institution',
            parent=self.styles['Normal'],
            fontSize=14,
            spaceAfter=5,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        )
        
        # Address style
        self.address_style = ParagraphStyle(
            'Address',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=3,
            alignment=TA_LEFT,
            fontName='Helvetica'
        )
        
        # Report title style (main title)
        self.report_title_style = ParagraphStyle(
            'ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=8,
            spaceBefore=0,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        )
        
        # Report subtitle style
        self.report_subtitle_style = ParagraphStyle(
            'ReportSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            spaceAfter=0,
            spaceBefore=0,
            alignment=TA_LEFT,
            fontName='Helvetica'
        )
        
        # Period info style
        self.period_style = ParagraphStyle(
            'PeriodInfo',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=4,
            spaceBefore=0,
            alignment=TA_RIGHT,
            fontName='Helvetica'
        )
        
        # Section header style
        self.section_style = ParagraphStyle(
            'CustomSection',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=10,
            spaceBefore=25,
            fontName='Helvetica-Bold',
            alignment=TA_LEFT,
            textColor=colors.HexColor('#272343')  # Dark blue
        )
        
        # Normal text style
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            fontName='Helvetica'
        )
        
        # Small text style
        self.small_style = ParagraphStyle(
            'CustomSmall',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=6,
            fontName='Helvetica'
        )
    
    def generate_pdf(self, export_data, filename, date_range=None):
        """Generate PDF report lengkap"""
        try:
            doc = SimpleDocTemplate(
                filename,
                pagesize=A4,
                rightMargin=60,
                leftMargin=60,
                topMargin=60,
                bottomMargin=50
            )
            
            story = []
            
            # Track missing data untuk note di bawah
            missing_data = []
            
            # Add header
            story.extend(self.create_header(date_range))
            
            # Add sections hanya jika ada data
            if export_data.get('total_questions', 0) > 0 or export_data.get('unique_users', 0) > 0:
                story.extend(self.create_summary_section(export_data))
            else:
                missing_data.append("Ringkasan Statistik")
            
            if export_data.get('top_questions') and len(export_data.get('top_questions', [])) > 0:
                story.extend(self.create_top_questions_section(export_data))
            else:
                missing_data.append("Top Pertanyaan")
            
            if export_data.get('intent_analysis') and len(export_data.get('intent_analysis', {})) > 0:
                story.extend(self.create_intent_analysis_section(export_data))
            else:
                missing_data.append("Analisis Intent")
            
            if export_data.get('location_analysis') and len(export_data.get('location_analysis', [])) > 0:
                story.extend(self.create_location_analysis_section(export_data))
            else:
                missing_data.append("Analisis Lokasi")
            
            if export_data.get('time_analysis', {}).get('hourly'):
                story.extend(self.create_time_analysis_section(export_data))
            else:
                missing_data.append("Analisis Tren Waktu")
            
            if export_data.get('raw_data') and len(export_data.get('raw_data', [])) > 0:
                story.extend(self.create_raw_data_section(export_data))
            else:
                missing_data.append("Data Mentah Pertanyaan")
            
            # Add note untuk data yang tidak ada
            if missing_data:
                story.extend(self.create_missing_data_note(missing_data, date_range))
            
            story.extend(self.create_footer())
            
            # Build PDF
            doc.build(story, onFirstPage=self.add_page_number, onLaterPages=self.add_page_number)
            
            logger.info(f"PDF report generated successfully: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            return False
    
    def create_header(self, date_range=None):
        """Create PDF header dengan logo, kop surat, dan judul laporan"""
        story = []
        
        # Langsung cari logo di path yang benar - TIDAK ADA FALLBACK
        base_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(base_dir, 'static', 'Image', 'logo', 'logo.png')
        logo_path = os.path.abspath(os.path.normpath(logo_path))
        
        # Pastikan logo ada
        if not os.path.exists(logo_path):
            raise FileNotFoundError(f"Logo file not found at: {logo_path}")
        
        if not os.path.isfile(logo_path):
            raise ValueError(f"Logo path is not a file: {logo_path}")
        
        if os.path.getsize(logo_path) == 0:
            raise ValueError(f"Logo file is empty: {logo_path}")
        
        # Load logo dengan ReportLab - TIDAK ADA FALLBACK
        logo_path_to_use = logo_path
        temp_logo_path = None
        target_width = 1.5 * inch
        target_height = 1.5 * inch  # Default, akan di-update jika PIL tersedia
        
        try:
            # Convert RGBA to RGB dan resize jika perlu
            from PIL import Image as PILImage
            img = PILImage.open(logo_path)
            
            # Calculate target size dengan maintain aspect ratio
            original_width, original_height = img.size
            aspect_ratio = original_height / original_width
            target_height = target_width * aspect_ratio
            
            # Convert RGBA to RGB jika perlu
            if img.mode == 'RGBA':
                # Create white background untuk RGBA
                rgb_img = PILImage.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[3])
                img = rgb_img
                logger.info(f"Converted RGBA logo to RGB")
            
            # Resize image dengan PIL untuk maintain quality dan aspect ratio
            resized_img = img.resize((int(target_width), int(target_height)), PILImage.Resampling.LANCZOS)
            
            # Save temporary processed version
            import tempfile
            temp_logo = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            temp_logo_path = temp_logo.name
            resized_img.save(temp_logo_path, 'PNG')
            temp_logo.close()
            logo_path_to_use = temp_logo_path
            logger.info(f"Logo processed and saved to: {logo_path_to_use} (size: {target_width}x{target_height})")
            
        except ImportError:
            logger.debug("PIL/Pillow not available, using original logo")
            logo_path_to_use = logo_path
            # Jika PIL tidak ada, gunakan default square size
        except Exception as e:
            logger.warning(f"Could not process logo: {e}, using original")
            logo_path_to_use = logo_path
        
        # Load dengan ReportLab - PASTIKAN BERHASIL
        try:
            # ReportLab Image: set width dan height (sudah di-resize dengan PIL jadi aspect ratio sudah benar)
            logo_element = RLImage(logo_path_to_use, width=target_width, height=target_height)
            logger.info(f"Logo loaded successfully from: {logo_path_to_use}")
            
        except Exception as e:
            logger.error(f"Failed to load logo with ReportLab: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise Exception(f"Cannot load logo image: {e}")
        
        # Cleanup temp file jika ada (akan dihapus setelah PDF dibuat)
        if temp_logo_path and os.path.exists(temp_logo_path):
            try:
                # Schedule cleanup after a delay (file masih digunakan oleh ReportLab)
                import atexit
                def cleanup_temp():
                    try:
                        if os.path.exists(temp_logo_path):
                            os.unlink(temp_logo_path)
                    except:
                        pass
                atexit.register(cleanup_temp)
            except:
                pass
        
        # Kop Surat
        kop_surat = [
            Paragraph("BADAN METEOROLOGI, KLIMATOLOGI, DAN GEOFISIKA (BMKG) ", self.institution_style),
           
            Spacer(1, 6),
            Paragraph("Jl. Angkasa I No.2, Kemayoran, Jakarta Pusat 10620", self.address_style),
            Paragraph("Telp: (021) 4246321 | Fax: (021) 4246703", self.address_style),
            Paragraph("Website: www.bmkg.go.id | Email: info@bmkg.go.id", self.address_style)
        ]
        
        kop_surat_table = Table([[item] for item in kop_surat], colWidths=[5*inch])
        kop_surat_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        
        # Header: Logo + Kop Surat dengan spacing yang lebih baik
        header_table = Table([
            [logo_element, kop_surat_table]
        ], colWidths=[1.8*inch, 5.2*inch])
        header_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (0, 0), 0),
            ('RIGHTPADDING', (0, 0), (0, 0), 0),
            ('LEFTPADDING', (1, 0), (1, 0), 25),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 20))
        
        # Prepare period info
        if date_range and date_range.get('startDate') and date_range.get('endDate'):
            start_date = datetime.fromisoformat(date_range['startDate']).strftime('%d %b %Y')
            end_date = datetime.fromisoformat(date_range['endDate']).strftime('%d %b %Y')
            period_text = f"Periode: {start_date} – {end_date}"
        else:
            period_text = f"Tanggal: {datetime.now().strftime('%d %b %Y')}"
        
        created_text = f"Dibuat: {datetime.now().strftime('%d %b %Y, %H:%M WIB')}"
        
        # Period info (right aligned)
        period_para = Paragraph(period_text, self.period_style)
        created_para = Paragraph(created_text, self.period_style)
        
        period_table = Table([
            [period_para],
            [created_para]
        ], colWidths=[7*inch])
        period_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        story.append(period_table)
        story.append(Spacer(1, 15))
        
        # Thin divider dengan warna biru
        divider = Table([['']], colWidths=[7*inch])
        divider.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 2, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 0),
            ('BOTTOMPADDING', (0, 0), (0, 0), 0),
        ]))
        story.append(divider)
        story.append(Spacer(1, 25))
        
        return story
    
    def create_summary_section(self, data):
        """Create summary statistics section"""
        story = []
        
        # Section header
        section_header = Paragraph("RINGKASAN STATISTIK", self.section_style)
        story.append(section_header)
        
        # Underline dengan warna biru
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        # Summary table
        summary_data = [
            ['METRIK', 'NILAI'],
            ['Total Pertanyaan', str(data.get('total_questions', 0))],
            ['User Unik', str(data.get('unique_users', 0))],
            ['Pertanyaan 24 Jam Terakhir', str(data.get('recent_questions', 0))],
            ['Tanggal Laporan', datetime.now().strftime('%d/%m/%Y %H:%M')]
        ]
        
        summary_table = Table(summary_data, colWidths=[3.8*inch, 2.2*inch])
        summary_table.setStyle(self.get_table_style())
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def create_top_questions_section(self, data):
        """Create top questions section"""
        story = []
        
        section_header = Paragraph("TOP PERTANYAAN TERPOPULER", self.section_style)
        story.append(section_header)
        
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        top_questions = data.get('top_questions', [])
        
        if top_questions:
            table_data = [['RANK', 'PERTANYAAN', 'FREKUENSI']]
            
            for i, (question, count) in enumerate(top_questions, 1):
                display_question = question[:60] + "..." if len(question) > 60 else question
                table_data.append([str(i), display_question, str(count)])
            
            questions_table = Table(table_data, colWidths=[0.7*inch, 4.3*inch, 1*inch])
            style = self.get_table_style()
            style.append(('ALIGN', (1, 1), (1, -1), 'LEFT'))
            style.append(('LEFTPADDING', (1, 1), (1, -1), 10))
            questions_table.setStyle(TableStyle(style))
            
            story.append(questions_table)
        else:
            story.append(Paragraph("Belum ada data pertanyaan", self.normal_style))
        
        story.append(Spacer(1, 20))
        return story
    
    def create_intent_analysis_section(self, data):
        """Create intent analysis section"""
        story = []
        
        section_header = Paragraph("ANALISIS INTENT", self.section_style)
        story.append(section_header)
        
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        intent_analysis = data.get('intent_analysis', {})
        
        if intent_analysis:
            table_data = [['INTENT', 'JUMLAH', 'PERSENTASE']]
            
            for intent, (count, percentage) in intent_analysis.items():
                table_data.append([intent.title(), str(count), f"{percentage}%"])
            
            intent_table = Table(table_data, colWidths=[2.5*inch, 2*inch, 2.5*inch])
            style = self.get_table_style()
            style.append(('ALIGN', (0, 1), (0, -1), 'LEFT'))
            style.append(('LEFTPADDING', (0, 1), (0, -1), 12))
            intent_table.setStyle(TableStyle(style))
            
            story.append(intent_table)
        else:
            story.append(Paragraph("Belum ada data intent", self.normal_style))
        
        story.append(Spacer(1, 20))
        return story
    
    def create_location_analysis_section(self, data):
        """Create location analysis section"""
        story = []
        
        section_header = Paragraph("ANALISIS LOKASI POPULER", self.section_style)
        story.append(section_header)
        
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        location_analysis = data.get('location_analysis', [])
        
        if location_analysis:
            table_data = [['LOKASI', 'FREKUENSI']]
            
            for location, count in location_analysis[:10]:
                table_data.append([location, str(count)])
            
            location_table = Table(table_data, colWidths=[4*inch, 3*inch])
            style = self.get_table_style()
            style.append(('ALIGN', (0, 1), (0, -1), 'LEFT'))
            style.append(('LEFTPADDING', (0, 1), (0, -1), 12))
            location_table.setStyle(TableStyle(style))
            
            story.append(location_table)
        else:
            story.append(Paragraph("Belum ada data lokasi", self.normal_style))
        
        story.append(Spacer(1, 20))
        return story
    
    def create_time_analysis_section(self, data):
        """Create time analysis section"""
        story = []
        
        section_header = Paragraph("ANALISIS TREN WAKTU", self.section_style)
        story.append(section_header)
        
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        time_analysis = data.get('time_analysis', {})
        
        if time_analysis.get('hourly'):
            hours = time_analysis['hourly']
            sorted_hours = sorted(hours.items(), key=lambda x: x[1], reverse=True)[:5]
            
            table_data = [['JAM', 'JUMLAH PERTANYAAN']]
            for hour, count in sorted_hours:
                table_data.append([hour, str(count)])
            
            time_table = Table(table_data, colWidths=[3*inch, 4*inch])
            time_table.setStyle(TableStyle(self.get_table_style()))
            
            story.append(time_table)
        else:
            story.append(Paragraph("Belum ada data waktu", self.normal_style))
        
        story.append(Spacer(1, 20))
        return story
    
    def create_raw_data_section(self, data):
        """Create raw data section"""
        story = []
        
        section_header = Paragraph("DATA MENTAH PERTANYAAN", self.section_style)
        story.append(section_header)
        
        underline = Table([['']], colWidths=[7*inch])
        underline.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (0, 0), 1.5, colors.HexColor('#59c3e7')),
            ('TOPPADDING', (0, 0), (0, 0), 2),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(underline)
        
        raw_data = data.get('raw_data', [])
        
        if raw_data:
            limited_data = raw_data[:50]
            
            table_data = [['NO', 'TIMESTAMP', 'USER ID', 'PERTANYAAN']]
            
            for i, item in enumerate(limited_data, 1):
                timestamp = item['timestamp'].strftime('%d/%m/%Y %H:%M')
                user_id = item['user_id'][:15] + "..." if len(item['user_id']) > 15 else item['user_id']
                question = item['question'][:40] + "..." if len(item['question']) > 40 else item['question']
                
                table_data.append([str(i), timestamp, user_id, question])
            
            raw_table = Table(table_data, colWidths=[0.6*inch, 1.3*inch, 1.4*inch, 2.7*inch])
            style = self.get_table_style()
            style.append(('ALIGN', (3, 1), (3, -1), 'LEFT'))
            style.append(('LEFTPADDING', (3, 1), (3, -1), 8))
            style.append(('FONTSIZE', (0, 0), (-1, 0), 11))
            style.append(('FONTSIZE', (0, 1), (-1, -1), 9))
            raw_table.setStyle(TableStyle(style))
            
            story.append(raw_table)
            
            if len(raw_data) > 50:
                note_text = f"*Menampilkan 50 dari {len(raw_data)} total data"
                story.append(Paragraph(note_text, self.small_style))
        else:
            story.append(Paragraph("Belum ada data mentah", self.normal_style))
        
        story.append(Spacer(1, 20))
        return story
    
    def get_table_style(self):
        """Get standard table style dengan warna yang lebih menarik"""
        # Warna biru BMKG
        header_color = colors.HexColor('#59c3e7')  # Light blue
        header_text_color = colors.white
        border_color = colors.HexColor('#bae8e8')  # Light blue border
        row_color_1 = colors.white
        row_color_2 = colors.HexColor('#f0f9fa')  # Very light blue
        
        return [
            ('BACKGROUND', (0, 0), (-1, 0), header_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), header_text_color),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), row_color_1),
            ('GRID', (0, 0), (-1, -1), 0.5, border_color),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [row_color_1, row_color_2]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ]
    
    def create_missing_data_note(self, missing_data, date_range):
        """Create note untuk data yang tidak ada"""
        story = []
        story.append(Spacer(1, 20))
        
        # Prepare date range text
        if date_range and date_range.get('startDate') and date_range.get('endDate'):
            start_date = datetime.fromisoformat(date_range['startDate']).strftime('%d %B %Y')
            end_date = datetime.fromisoformat(date_range['endDate']).strftime('%d %B %Y')
            period_text = f"Data pada periode {start_date} sampai {end_date}"
        else:
            period_text = f"Data pada tanggal {datetime.now().strftime('%d %B %Y')}"
        
        # Create note text
        missing_list = ", ".join(missing_data)
        note_text = f"<b>Catatan:</b> {period_text} tidak memiliki data untuk: {missing_list}."
        
        # Style untuk note
        note_style = ParagraphStyle(
            'NoteStyle',
            parent=self.normal_style,
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            backColor=colors.HexColor('#f0f9fa'),
            borderPadding=10,
            spaceAfter=10,
            alignment=TA_LEFT
        )
        
        note_para = Paragraph(note_text, note_style)
        
        # Table untuk note dengan background
        note_table = Table([[note_para]], colWidths=[7*inch])
        note_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#f0f9fa')),
            ('VALIGN', (0, 0), (0, 0), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (0, 0), 15),
            ('RIGHTPADDING', (0, 0), (0, 0), 15),
            ('TOPPADDING', (0, 0), (0, 0), 12),
            ('BOTTOMPADDING', (0, 0), (0, 0), 12),
            ('BOX', (0, 0), (0, 0), 1, colors.HexColor('#bae8e8')),
        ]))
        
        story.append(note_table)
        story.append(Spacer(1, 15))
        
        return story
    
    def create_footer(self):
        """Create PDF footer dengan styling yang lebih baik"""
        story = []
        story.append(Spacer(1, 25))
        
        # Divider untuk footer
        footer_divider = Table([['']], colWidths=[7*inch])
        footer_divider.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (0, 0), 1, colors.HexColor('#bae8e8')),
            ('TOPPADDING', (0, 0), (0, 0), 10),
            ('BOTTOMPADDING', (0, 0), (0, 0), 10),
        ]))
        story.append(footer_divider)
        
        footer_text = f"Laporan ini dibuat secara otomatis oleh BMKG Admin Dashboard pada {datetime.now().strftime('%d %B %Y, %H:%M WIB')}"
        footer_para = Paragraph(footer_text, self.small_style)
        footer_table = Table([[footer_para]], colWidths=[7*inch])
        footer_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),
            ('VALIGN', (0, 0), (0, 0), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (0, 0), 5),
            ('BOTTOMPADDING', (0, 0), (0, 0), 5),
        ]))
        story.append(footer_table)
        
        return story
    
    def add_page_number(self, canvas, doc):
        """Add page number to PDF - centered at bottom dengan styling yang lebih baik"""
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#272343'))  # Dark blue text
        page_num = canvas.getPageNumber()
        text = f"Halaman {page_num}"
        width = doc.pagesize[0]
        text_width = canvas.stringWidth(text, 'Helvetica', 9)
        x = (width - text_width) / 2
        canvas.drawString(x, 25, text)
        canvas.restoreState()

# Global instance
pdf_export_handler = PDFExportHandler()

