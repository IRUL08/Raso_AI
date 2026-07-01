# ============================================================
# RASO AI - PPT GENERATOR (V2 - Tanpa Latar Belakang & Kesimpulan)
# ============================================================

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

# ── Warna Palette ─────────────────────────────────────
BG_DARK      = RGBColor(0x0F, 0x0F, 0x14)
BG_CARD      = RGBColor(0x1A, 0x1A, 0x22)
BG_CODE      = RGBColor(0x12, 0x12, 0x1A)
ACCENT_GOLD  = RGBColor(0xD9, 0xA0, 0x3D)
ACCENT_GREEN = RGBColor(0x34, 0xD3, 0x99)
ACCENT_BLUE  = RGBColor(0x60, 0xA5, 0xFA)
ACCENT_RED   = RGBColor(0xF8, 0x71, 0x71)
ACCENT_PURPLE= RGBColor(0xA7, 0x8B, 0xFA)
TEXT_WHITE    = RGBColor(0xF5, 0xF5, 0xF5)
TEXT_GRAY     = RGBColor(0x9C, 0x9C, 0xA8)
TEXT_MUTED    = RGBColor(0x6B, 0x6B, 0x78)
BORDER_SUBTLE = RGBColor(0x2A, 0x2A, 0x35)
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

def set_slide_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape_rect(slide, left, top, width, height, fill_color, border_color=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.fill.solid()
        shape.line.fill.fore_color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_text_box(slide, left, top, width, height, text, font_size=14,
                 color=TEXT_WHITE, bold=False, alignment=PP_ALIGN.LEFT, font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_multiline_text(slide, left, top, width, height, lines, font_size=13,
                       color=TEXT_WHITE, bold=False):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_after = Pt(4)
        if isinstance(line, tuple):
            txt, clr, bld = line[0], line[1], line[2]
            fs = line[3] if len(line) > 3 else font_size
        else:
            txt, clr, bld, fs = line, color, bold, font_size
        p.text = txt
        p.font.size = Pt(fs)
        p.font.color.rgb = clr
        p.font.bold = bld
        p.alignment = PP_ALIGN.LEFT
    return txBox

def add_code_block(slide, left, top, width, height, code_text, font_size=10):
    add_shape_rect(slide, left, top, width, height, BG_CODE, BORDER_SUBTLE)
    txBox = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.15),
                                     width - Inches(0.5), height - Inches(0.3))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(code_text.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = ACCENT_GREEN
        p.font.name = "Cascadia Code"
        p.space_after = Pt(1)

def add_accent_line(slide, left, top, width, color=ACCENT_GOLD):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(3))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()

def add_badge(slide, left, top, text, color=ACCENT_GOLD):
    w, h = Inches(2.3), Inches(0.35)
    add_shape_rect(slide, left, top, w, h, BG_CARD, color)
    add_text_box(slide, left, top, w, h, text, font_size=10, color=color,
                 bold=True, alignment=PP_ALIGN.CENTER)

def add_placeholder_box(slide, left, top, width, height, label="Screenshot"):
    add_shape_rect(slide, left, top, width, height, BG_CARD, BORDER_SUBTLE)
    add_text_box(slide, left, top + height/2 - Inches(0.3), width, Inches(0.6),
                 f"📷  {label}", font_size=14, color=TEXT_MUTED, alignment=PP_ALIGN.CENTER)

def add_numbering_circle(slide, left, top, number, color=ACCENT_GOLD):
    size = Inches(0.4)
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, size, size)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    p = shape.text_frame.paragraphs[0]
    p.text = str(number)
    p.font.size = Pt(12)
    p.font.color.rgb = BG_DARK
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

def add_section_header(slide, section_num, title, subtitle, presenter, color):
    add_accent_line(slide, Inches(0.6), Inches(0.5), Inches(1.5), color)
    add_text_box(slide, Inches(0.6), Inches(0.6), Inches(5), Inches(0.5),
                 f"BAGIAN {section_num}", font_size=11, color=color, bold=True)
    add_text_box(slide, Inches(0.6), Inches(0.95), Inches(10), Inches(0.7),
                 title, font_size=30, color=TEXT_WHITE, bold=True)
    add_text_box(slide, Inches(0.6), Inches(1.55), Inches(10), Inches(0.4),
                 subtitle, font_size=14, color=TEXT_GRAY)
    add_badge(slide, Inches(10.5), Inches(0.55), f"🎤 {presenter}", color)


# ╔═══════════════════════════════════════════════════════╗
# ║  SLIDE 1 — COVER                                     ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_shape_rect(slide, Inches(0), Inches(0), SLIDE_W, Pt(4), ACCENT_GOLD)
add_shape_rect(slide, Inches(0), Inches(7.45), SLIDE_W, Pt(4), ACCENT_GOLD)

add_text_box(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(0.5),
             "IMPLEMENTASI & DEMO SISTEM", font_size=14, color=ACCENT_GOLD, bold=True, alignment=PP_ALIGN.CENTER)
add_text_box(slide, Inches(0.8), Inches(2.1), Inches(11.5), Inches(1.2),
             "RasoAI", font_size=60, color=TEXT_WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_text_box(slide, Inches(0.8), Inches(3.2), Inches(11.5), Inches(0.6),
             "Asisten Kuliner Pintar Berbasis AI", font_size=18, color=TEXT_GRAY, alignment=PP_ALIGN.CENTER)

add_accent_line(slide, Inches(5.5), Inches(5.3), Inches(2.3))
add_text_box(slide, Inches(0.8), Inches(5.5), Inches(11.5), Inches(0.35),
             "Salsabillah R. • Ainni A. • Putra S. • Mhd Khairul H. • Farisah P.",
             font_size=13, color=TEXT_GRAY, alignment=PP_ALIGN.CENTER)

# ╔═══════════════════════════════════════════════════════╗
# ║  BAGIAN 1 — SALSABILLAH (Teori AI & CNN)             ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "01", "Computer Vision & CNN", "Dasar Pengenalan Gambar", "Salsabillah R.", ACCENT_PURPLE)

add_multiline_text(slide, Inches(0.8), Inches(2.2), Inches(5.5), Inches(4.5), [
    ("MobileNetV2", ACCENT_PURPLE, True, 15),
    ("", TEXT_GRAY, False, 6),
    ("•  Arsitektur deep learning ringan & efisien", TEXT_GRAY, False, 12),
    ("•  Akurasi tinggi menggunakan depthwise separable", TEXT_GRAY, False, 12),
    ("•  Dilatih dengan dataset makanan Padang", TEXT_GRAY, False, 12),
])
add_placeholder_box(slide, Inches(6.8), Inches(2.2), Inches(5.5), Inches(4.5), "Screenshot cnn_service.py")

# Flowchart CNN
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "01", "Alur Prediksi CNN", "Dari Gambar Mentah ke Output Kelas", "Salsabillah R.", ACCENT_PURPLE)
add_placeholder_box(slide, Inches(0.8), Inches(2.5), Inches(11.5), Inches(3.5), "Diagram Alur CNN & Screenshot Prediksi")

# ╔═══════════════════════════════════════════════════════╗
# ║  BAGIAN 2 — AINNI (Arsitektur & Kebutuhan)           ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "02", "Arsitektur Sistem", "Integrasi Komponen RasoAI", "Ainni Az-Zahra", ACCENT_BLUE)
add_placeholder_box(slide, Inches(0.8), Inches(2.3), Inches(11.5), Inches(4.5), "Screenshot Diagram Arsitektur dari Laporan")

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "02", "Lingkungan Pengembangan", "Spesifikasi Hardware & Software", "Ainni Az-Zahra", ACCENT_BLUE)
add_multiline_text(slide, Inches(0.8), Inches(2.4), Inches(5.0), Inches(4.0), [
    ("HARDWARE", ACCENT_GOLD, True, 15),
    ("•  CPU: Intel / AMD Ryzen", TEXT_GRAY, False, 12),
    ("•  RAM: 8GB - 16GB", TEXT_GRAY, False, 12),
    ("•  Storage: SSD", TEXT_GRAY, False, 12),
])
add_multiline_text(slide, Inches(6.8), Inches(2.4), Inches(5.0), Inches(4.0), [
    ("SOFTWARE & STACK", ACCENT_BLUE, True, 15),
    ("•  Python 3.10+ (Backend)", TEXT_GRAY, False, 12),
    ("•  Next.js 16 (Frontend)", TEXT_GRAY, False, 12),
    ("•  FastAPI, TensorFlow, FAISS", TEXT_GRAY, False, 12),
    ("•  Groq API & Llama 3.3", TEXT_GRAY, False, 12),
])

# ╔═══════════════════════════════════════════════════════╗
# ║  BAGIAN 3 — PUTRA (Backend API & Dataset)            ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "03", "Dataset & Endpoint API", "Routing & Pengolahan Data", "Putra Supriyanto", ACCENT_GOLD)
add_placeholder_box(slide, Inches(0.8), Inches(2.2), Inches(5.5), Inches(2.2), "Screenshot Dataset Makanan")
add_placeholder_box(slide, Inches(6.8), Inches(2.2), Inches(5.5), Inches(4.5), "Screenshot main.py & endpoints.py")

# ╔═══════════════════════════════════════════════════════╗
# ║  BAGIAN 4 — KHAIRUL (Inti RAG & LLM)                 ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "04", "RAG & LLM (Groq API)", "Menjawab dengan Fakta (Tanpa Halusinasi)", "Mhd Khairul Hatami", RGBColor(0xF0, 0x90, 0x30))
add_multiline_text(slide, Inches(0.8), Inches(2.2), Inches(5.5), Inches(4.5), [
    ("Retrieval-Augmented Generation", RGBColor(0xF0, 0x90, 0x30), True, 14),
    ("• FAISS & HuggingFace Embeddings", TEXT_GRAY, False, 12),
    ("", TEXT_GRAY, False, 4),
    ("Groq API & Llama 3.3", RGBColor(0xF0, 0x90, 0x30), True, 14),
    ("• Streaming teks super cepat", TEXT_GRAY, False, 12),
    ("• Persona: Siti (Ahli Gizi)", TEXT_GRAY, False, 12),
])
add_placeholder_box(slide, Inches(6.8), Inches(2.2), Inches(5.5), Inches(4.5), "Screenshot rag_service.py & llm_service.py")

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "04", "Demo: Chatbot & Persona", "Bagaimana bot merespons", "Mhd Khairul Hatami", RGBColor(0xF0, 0x90, 0x30))
add_placeholder_box(slide, Inches(0.8), Inches(2.5), Inches(11.5), Inches(4.0), "Screenshot Aplikasi (Bot menjawab sejarah/fakta)")

# ╔═══════════════════════════════════════════════════════╗
# ║  BAGIAN 5 — FARISAH (Frontend & Demo)                ║
# ╚═══════════════════════════════════════════════════════╝
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "05", "Frontend & UI/UX", "Antarmuka Interaktif Next.js", "Farisah Putri Prasanti", ACCENT_GREEN)
add_placeholder_box(slide, Inches(0.8), Inches(2.5), Inches(5.5), Inches(4.0), "Screenshot kode page.tsx / grafik")
add_placeholder_box(slide, Inches(6.8), Inches(2.5), Inches(5.5), Inches(4.0), "Screenshot Grafik Gizi Recharts")

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_section_header(slide, "05", "Live Demo Aplikasi", "Mendemonstrasikan fungsi aplikasi", "Farisah Putri Prasanti", ACCENT_GREEN)
add_multiline_text(slide, Inches(0.8), Inches(2.3), Inches(11.5), Inches(4.5), [
    ("Alur Live Demo:", ACCENT_GREEN, True, 16),
    ("1. Buka Terminal (Frontend & Backend)", TEXT_WHITE, False, 14),
    ("2. Tampilkan Halaman Utama RasoAI", TEXT_WHITE, False, 14),
    ("3. Upload Foto Makanan (CNN Prediksi)", TEXT_WHITE, False, 14),
    ("4. Ajukan Pertanyaan ke Bot", TEXT_WHITE, False, 14),
    ("5. Tampilkan Visualisasi Gizi", TEXT_WHITE, False, 14),
])

# Simpan PPT
output_path = "d:/Raso_AI/Presentasi_RasoAI_V2.pptx"
prs.save(output_path)
print("PPT V2 generated at:", output_path)
