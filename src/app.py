import streamlit as st
import json
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from ui.language_manager import get_text, initialize_language
from ui.chat_interface import render_chat_interface
from ui.progress_view import (
    render_progress,
    render_requirements_summary
)

# PDF libraries
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)

import arabic_reshaper
from bidi.algorithm import get_display


# ==========================================
# PDF HELPER FUNCTIONS
# ==========================================

def register_arabic_font():

    font_paths = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/tahoma.ttf",
        "C:/Windows/Fonts/calibri.ttf"
    ]

    registered_fonts = pdfmetrics.getRegisteredFontNames()

    if "ReqFlowArabic" in registered_fonts:
        return "ReqFlowArabic"

    for font_path in font_paths:

        if Path(font_path).exists():

            pdfmetrics.registerFont(
                TTFont("ReqFlowArabic", font_path)
            )

            return "ReqFlowArabic"

    raise FileNotFoundError(
        "لم يتم العثور على خط عربي في Windows."
    )


def shape_arabic(text):

    text = str(text)

    reshaped_text = arabic_reshaper.reshape(text)

    return get_display(reshaped_text)


def make_pdf_paragraph(text, style, is_ar):

    text = str(text)

    if is_ar:
        text = shape_arabic(text)

    safe_text = escape(text).replace("\n", "<br/>")

    return Paragraph(safe_text, style)


def format_pdf_items(items, is_ar):

    if not isinstance(items, list) or not items:

        return [
            "لا توجد بيانات مسجلة."
            if is_ar else
            "No data recorded."
        ]

    formatted = []

    for index, item in enumerate(items, start=1):

        if isinstance(item, dict):

            parts = []

            for key, value in item.items():

                if isinstance(value, (dict, list)):
                    value = json.dumps(
                        value,
                        ensure_ascii=False
                    )

                parts.append(f"{key}: {value}")

            formatted.append(
                f"{index}. " + " | ".join(parts)
            )

        else:

            formatted.append(f"{index}. {item}")

    return formatted


def generate_srs_pdf(data, language):

    is_ar = language == "العربية"

    font_name = register_arabic_font()

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    alignment = TA_RIGHT if is_ar else TA_LEFT

    title_style = ParagraphStyle(
        "PDFTitle",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=20,
        leading=30,
        textColor=colors.HexColor("#51338A"),
        alignment=alignment,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "PDFHeading",
        parent=styles["Heading2"],
        fontName=font_name,
        fontSize=14,
        leading=22,
        textColor=colors.HexColor("#51338A"),
        alignment=alignment,
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "PDFBody",
        parent=styles["BodyText"],
        fontName=font_name,
        fontSize=10,
        leading=18,
        alignment=alignment,
        spaceAfter=8
    )

    story = []

    overview = data.get("project_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    if is_ar:

        title = "وثيقة متطلبات النظام"
        overview_title = "1. نظرة عامة على المشروع"

        name_label = "اسم المشروع"
        description_label = "وصف المشروع"

        sections = [
            ("2. أصحاب المصلحة", "stakeholders"),
            ("3. المتطلبات الوظيفية", "functional_requirements"),
            ("4. المتطلبات غير الوظيفية", "non_functional_requirements"),
            ("5. القيود التقنية", "technical_constraints"),
            ("6. المعلومات الناقصة", "missing_fields"),
            ("7. الأسئلة المفتوحة", "open_questions")
        ]

    else:

        title = "Software Requirements Specification"
        overview_title = "1. Project Overview"

        name_label = "Project Name"
        description_label = "Project Description"

        sections = [
            ("2. Stakeholders", "stakeholders"),
            ("3. Functional Requirements", "functional_requirements"),
            ("4. Non-Functional Requirements", "non_functional_requirements"),
            ("5. Technical Constraints", "technical_constraints"),
            ("6. Missing Fields", "missing_fields"),
            ("7. Open Questions", "open_questions")
        ]

    story.append(
        make_pdf_paragraph("ReqFlow AI", title_style, is_ar)
    )

    story.append(
        make_pdf_paragraph(title, title_style, is_ar)
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#8B5CF6")
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        make_pdf_paragraph(
            overview_title,
            heading_style,
            is_ar
        )
    )

    story.append(
        make_pdf_paragraph(
            f"{name_label}: {overview.get('name') or 'غير محدد'}",
            body_style,
            is_ar
        )
    )

    story.append(
        make_pdf_paragraph(
            f"{description_label}: {overview.get('description') or 'غير محدد'}",
            body_style,
            is_ar
        )
    )

    for section_title, key in sections:

        story.append(
            make_pdf_paragraph(
                section_title,
                heading_style,
                is_ar
            )
        )

        items = format_pdf_items(
            data.get(key, []),
            is_ar
        )

        for item in items:

            story.append(
                make_pdf_paragraph(
                    item,
                    body_style,
                    is_ar
                )
            )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# MARKDOWN HELPER FUNCTIONS
# ==========================================

def format_markdown_items(items, is_ar):

    if not isinstance(items, list) or not items:

        return (
            "- لا توجد بيانات مسجلة."
            if is_ar else
            "- No data recorded."
        )

    formatted = []

    for index, item in enumerate(items, start=1):

        if isinstance(item, dict):

            parts = []

            for key, value in item.items():

                if isinstance(value, (dict, list)):
                    value = json.dumps(
                        value,
                        ensure_ascii=False,
                        indent=2
                    )

                parts.append(f"**{key}:** {value}")

            formatted.append(
                f"{index}. " + " | ".join(parts)
            )

        else:

            formatted.append(f"{index}. {item}")

    return "\n\n".join(formatted)


def generate_srs_markdown(data, language):

    is_ar = language == "العربية"

    overview = data.get("project_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    project_name = overview.get("name") or (
        "غير محدد" if is_ar else "Not specified"
    )

    project_description = overview.get("description") or (
        "غير محدد" if is_ar else "Not specified"
    )

    if is_ar:

        title = "# وثيقة متطلبات البرمجيات (SRS)"

        overview_title = "## 1. نظرة عامة على المشروع"
        stakeholders_title = "## 2. أصحاب المصلحة"
        functional_title = "## 3. المتطلبات الوظيفية"
        nonfunctional_title = "## 4. المتطلبات غير الوظيفية"
        technical_title = "## 5. القيود التقنية"
        missing_title = "## 6. المعلومات الناقصة"
        questions_title = "## 7. الأسئلة المفتوحة"

        name_label = "اسم المشروع"
        description_label = "وصف المشروع"

    else:

        title = "# Software Requirements Specification (SRS)"

        overview_title = "## 1. Project Overview"
        stakeholders_title = "## 2. Stakeholders"
        functional_title = "## 3. Functional Requirements"
        nonfunctional_title = "## 4. Non-Functional Requirements"
        technical_title = "## 5. Technical Constraints"
        missing_title = "## 6. Missing Fields"
        questions_title = "## 7. Open Questions"

        name_label = "Project Name"
        description_label = "Project Description"

    sections = [
        (stakeholders_title, "stakeholders"),
        (functional_title, "functional_requirements"),
        (nonfunctional_title, "non_functional_requirements"),
        (technical_title, "technical_constraints"),
        (missing_title, "missing_fields"),
        (questions_title, "open_questions")
    ]

    content = [
        title,
        "",
        "**ReqFlow AI**",
        "",
        overview_title,
        "",
        f"**{name_label}:** {project_name}",
        "",
        f"**{description_label}:** {project_description}",
        ""
    ]

    for section_title, key in sections:

        content.extend([
            section_title,
            "",
            format_markdown_items(
                data.get(key, []),
                is_ar
            ),
            ""
        ])

    return "\n".join(content)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ReqFlow AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# SESSION STATE
# ==========================================

language = initialize_language()
is_ar = language == "العربية"

if "page" not in st.session_state:
    st.session_state.page = "home"

if "requirements_data" not in st.session_state:

    st.session_state.requirements_data = {
        "project_overview": {
            "name": "",
            "description": ""
        },
        "stakeholders": [],
        "functional_requirements": [],
        "non_functional_requirements": [],
        "technical_constraints": [],
        "missing_fields": [],
        "open_questions": []
    }


# ==========================================
# SYNC GEMINI DATA WITH APP DATA
# ==========================================

if isinstance(st.session_state.get("requirement_data"), dict):

    extracted = st.session_state.requirement_data
    current = st.session_state.requirements_data

    if not isinstance(current.get("project_overview"), dict):

        current["project_overview"] = {
            "name": "",
            "description": ""
        }

    extracted_overview = extracted.get(
        "project_overview",
        {}
    )

    if isinstance(extracted_overview, dict):

        current["project_overview"].update(
            extracted_overview
        )

    list_fields = [
        "stakeholders",
        "functional_requirements",
        "non_functional_requirements",
        "technical_constraints",
        "missing_fields",
        "open_questions"
    ]

    for key in list_fields:

        if key in extracted and isinstance(extracted[key], list):

            current[key] = extracted[key]

    st.session_state.requirements_data = current

data = st.session_state.requirements_data


# ==========================================
# TEXTS
# ==========================================

if is_ar:

    badge_text = "✦ مساعد ذكي لهندسة المتطلبات"

    heading_html = (
        'مرحباً بك في<br>'
        '<span class="hero-gradient">ReqFlow AI</span>'
    )

    description_html = (
        'كل مشروع رائع يبدأ بفكرة.<br>'
        'دعنا نساعدك على تحويل فكرتك إلى متطلبات '
        'برمجية واضحة ومنظمة، خطوة بخطوة.'
    )

    start_text = "ابدأ رحلتك الآن  →"
    secondary_text = "اكتشف كيف نساعدك"
    feature_title = "لماذا ReqFlow AI؟"
    feature_desc = "كل ما تحتاجه لتنظيم فكرة مشروعك في مكان واحد."

    features = [
        ("✦", "محادثة ذكية", "تحدث عن فكرتك واحصل على أسئلة تساعدك على توضيحها."),
        ("◈", "تنظيم المتطلبات", "حوّل أفكارك إلى متطلبات وظيفية وغير وظيفية."),
        ("▤", "إنشاء مستند SRS", "احصل على مستند منظم لمتطلبات مشروعك.")
    ]

    footer_text = "صُنع لمساعدتك على تحويل الأفكار إلى مشاريع."
    workspace_title = "مساحة العمل"
    workspace_desc = "لنبدأ بتنظيم متطلبات مشروعك."
    back_text = "← الصفحة الرئيسية"
    chat_tab = "💬 المحادثة"
    summary_tab = "📋 ملخص المتطلبات"
    srs_tab = "📄 مستند SRS"
    clear_text = "🗑️ مسح المحادثة"
    language_label = "🌐 لغة التطبيق"
    welcome_workspace = "أهلاً بك في مساحة العمل"

else:

    badge_text = "✦ AI-Powered Requirements Assistant"

    heading_html = (
        'Welcome to<br>'
        '<span class="hero-gradient">ReqFlow AI</span>'
    )

    description_html = (
        'Every great project starts with an idea.<br>'
        'Let us transform your idea into clear, '
        'structured software requirements, step by step.'
    )

    start_text = "Start Your Journey  →"
    secondary_text = "Discover Our Features"
    feature_title = "Why ReqFlow AI?"
    feature_desc = "Everything you need to organize your project idea in one place."

    features = [
        ("✦", "Smart Conversation", "Describe your idea and get helpful follow-up questions."),
        ("◈", "Requirements Organization", "Turn your ideas into functional and non-functional requirements."),
        ("▤", "SRS Document", "Generate a structured software requirements document.")
    ]

    footer_text = "Turning ideas into organized software projects."
    workspace_title = "Workspace"
    workspace_desc = "Let's organize your project requirements."
    back_text = "← Home"
    chat_tab = "💬 Chat"
    summary_tab = "📋 Requirements Summary"
    srs_tab = "📄 SRS Document"
    clear_text = "🗑️ Clear Conversation"
    language_label = "🌐 App Language"
    welcome_workspace = "Welcome to your workspace"


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #090B18;
    --purple: #8B5CF6;
    --blue: #3B82F6;
    --text: #F5F3FF;
    --muted: #A5A6C4;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 10%, rgba(124,58,237,.16), transparent 35%),
        radial-gradient(ellipse at 90% 15%, rgba(37,99,235,.13), transparent 35%),
        #090B18;
    color: var(--text);
}

html, body, [class*="css"] {
    font-family: 'Inter', 'Cairo', sans-serif;
}

.main .block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #15142C, #10182C);
    border-right: 1px solid rgba(255,255,255,.08);
}

[data-testid="stSidebar"] * {
    color: #F5F3FF;
}

.home-hero {
    position: relative;
    overflow: hidden;
    padding: 65px 45px;
    min-height: 380px;
    border-radius: 30px;
    background:
        radial-gradient(circle at 85% 15%, rgba(96,165,250,.35), transparent 35%),
        linear-gradient(120deg, #25164E 0%, #312078 45%, #153A78 100%);
    border: 1px solid rgba(196,181,253,.25);
    box-shadow: 0 25px 70px rgba(0,0,0,.30);
    margin-bottom: 35px;
}

.home-hero:after {
    content: "✦";
    position: absolute;
    right: 8%;
    top: 20%;
    font-size: 150px;
    color: rgba(255,255,255,.08);
}

.hero-badge {
    display: inline-block;
    padding: 9px 16px;
    background: rgba(255,255,255,.12);
    border: 1px solid rgba(255,255,255,.20);
    border-radius: 30px;
    color: #E9D5FF;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 25px;
}

.hero-heading {
    font-size: clamp(38px, 6vw, 62px);
    font-weight: 800;
    line-height: 1.35;
    color: white;
    position: relative;
    z-index: 1;
}

.hero-gradient {
    background: linear-gradient(90deg, #DDD6FE, #93C5FD, #FFFFFF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {
    color: #E0E7FF;
    font-size: 17px;
    line-height: 2;
    margin-top: 18px;
    max-width: 650px;
    position: relative;
    z-index: 1;
}

.section-heading {
    font-size: 26px;
    font-weight: 800;
    color: #F5F3FF;
    margin-bottom: 8px;
}

.section-description {
    color: #A5A6C4;
    margin-bottom: 25px;
}

.feature-card {
    height: 205px;
    padding: 25px;
    border-radius: 22px;
    background: linear-gradient(145deg, rgba(124,58,237,.15), rgba(37,99,235,.08));
    border: 1px solid rgba(167,139,250,.20);
    transition: .3s ease;
}

.feature-card:hover {
    border-color: rgba(167,139,250,.65);
    transform: translateY(-5px);
}

.feature-icon {
    font-size: 30px;
    margin-bottom: 15px;
    color: #C4B5FD;
}

.feature-title {
    font-size: 18px;
    font-weight: 700;
    color: white;
    margin-bottom: 10px;
}

.feature-description {
    color: #B9BAD2;
    font-size: 13px;
    line-height: 1.8;
}

.stButton > button {
    background: linear-gradient(100deg, #7C3AED, #2563EB);
    color: white;
    border: 1px solid rgba(255,255,255,.15);
    border-radius: 13px;
    min-height: 48px;
    font-weight: 700;
    transition: .25s ease;
}

.stButton > button:hover {
    border-color: #C4B5FD;
    box-shadow: 0 0 25px rgba(124,58,237,.35);
    transform: translateY(-2px);
    color: white;
}

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.045);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 16px;
    padding: 15px;
}

[data-testid="stChatInput"] {
    border: 1px solid rgba(167,139,250,.35);
    border-radius: 15px;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,.045);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 16px;
    padding: 15px;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, #7C3AED, #3B82F6);
}

div[data-testid="stExpander"] {
    border: 1px solid rgba(167,139,250,.20);
    border-radius: 14px;
}

.footer {
    text-align: center;
    color: #8589A5;
    font-size: 12px;
    padding: 40px 0 10px;
}

.workspace-header {
    padding: 25px;
    border-radius: 20px;
    background: linear-gradient(110deg, rgba(124,58,237,.20), rgba(37,99,235,.14));
    border: 1px solid rgba(167,139,250,.20);
    margin-bottom: 25px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LANGUAGE DIRECTION
# ==========================================

direction = "rtl" if is_ar else "ltr"

st.markdown(
    f"""
    <style>
    .main .block-container {{
        direction: {direction};
        text-align: {'right' if is_ar else 'left'};
    }}
    [data-testid="stSidebar"] {{
        direction: {direction};
        text-align: {'right' if is_ar else 'left'};
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 0 20px;">
        <div style="font-size:35px;">✦</div>
        <div style="font-size:25px;font-weight:800;">ReqFlow AI</div>
        <div style="color:#A5A6C4;font-size:11px;">
            SOFTWARE REQUIREMENTS ASSISTANT
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(f"### {language_label}")

    selected_language = st.selectbox(
        "Language",
        ["العربية", "English"],
        index=0 if is_ar else 1,
        label_visibility="collapsed",
        key="app_language_selector"
    )

    if selected_language != language:

        st.session_state.language = selected_language
        st.rerun()

    st.divider()

    if st.session_state.page == "workspace":

        st.markdown(
            "### " + (
                "📊 تقدم المشروع"
                if is_ar else
                "📊 Project Progress"
            )
        )

        render_progress(data, language)

        st.divider()

        if st.button(clear_text, use_container_width=True):

            st.session_state.messages = []
            st.session_state.requirement_data = None

            st.session_state.requirements_data = {
                "project_overview": {
                    "name": "",
                    "description": ""
                },
                "stakeholders": [],
                "functional_requirements": [],
                "non_functional_requirements": [],
                "technical_constraints": [],
                "missing_fields": [],
                "open_questions": []
            }

            st.rerun()

        if st.button(back_text, use_container_width=True):

            st.session_state.page = "home"
            st.rerun()


# ==========================================
# HOME PAGE
# ==========================================

if st.session_state.page == "home":

    hero_html = (
        f'<div class="home-hero" dir="{direction}">'
        f'<div class="hero-badge">{badge_text}</div>'
        f'<div class="hero-heading">{heading_html}</div>'
        f'<div class="hero-description">{description_html}</div>'
        '</div>'
    )

    st.markdown(hero_html, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:

        st.markdown(
            f'<div class="feature-card" dir="{direction}">'
            f'<div class="feature-icon">{features[0][0]}</div>'
            f'<div class="feature-title">{features[0][1]}</div>'
            f'<div class="feature-description">{features[0][2]}</div>'
            '</div>',
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f'<div class="feature-card" dir="{direction}">'
            f'<div class="feature-icon">{features[1][0]}</div>'
            f'<div class="feature-title">{features[1][1]}</div>'
            f'<div class="feature-description">{features[1][2]}</div>'
            '</div>',
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f'<div class="feature-card" dir="{direction}">'
            f'<div class="feature-icon">{features[2][0]}</div>'
            f'<div class="feature-title">{features[2][1]}</div>'
            f'<div class="feature-description">{features[2][2]}</div>'
            '</div>',
            unsafe_allow_html=True
        )

    st.write("")

    st.markdown(
        f'<div class="section-heading" dir="{direction}">{feature_title}</div>'
        f'<div class="section-description" dir="{direction}">{feature_desc}</div>',
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1.5, 1])

    with center:

        if st.button(
            start_text,
            use_container_width=True,
            type="primary"
        ):

            st.session_state.page = "workspace"
            st.rerun()

    st.markdown(
        f'<div class="footer">{footer_text}<br>✦ ReqFlow AI · Built with Streamlit</div>',
        unsafe_allow_html=True
    )


# ==========================================
# WORKSPACE PAGE
# ==========================================

elif st.session_state.page == "workspace":

    st.markdown(
        f"""
        <div class="workspace-header" dir="{direction}">
            <div style="font-size:27px;font-weight:800;color:#DDD6FE;">
                ✦ {workspace_title}
            </div>
            <div style="color:#C4C6DC;margin-top:8px;">
                {workspace_desc}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    tab_chat, tab_summary, tab_srs = st.tabs([
        chat_tab,
        summary_tab,
        srs_tab
    ])

    # ==========================================
    # CHAT TAB
    # ==========================================

    with tab_chat:

        render_chat_interface(language)

    # ==========================================
    # SUMMARY TAB
    # ==========================================

    with tab_summary:

        render_requirements_summary(
            st.session_state.requirements_data,
            language
        )

    # ==========================================
    # SRS TAB - PDF AND MARKDOWN
    # ==========================================

    with tab_srs:

        st.markdown(
            "### 📄 " + (
                "مستند متطلبات البرنامج"
                if is_ar else
                "Software Requirements Specification"
            )
        )

        data = st.session_state.requirements_data

        overview = data.get("project_overview", {})

        if not isinstance(overview, dict):
            overview = {}

        has_data = any([
            bool(overview.get("name")),
            bool(overview.get("description")),
            bool(data.get("stakeholders")),
            bool(data.get("functional_requirements")),
            bool(data.get("non_functional_requirements")),
            bool(data.get("technical_constraints"))
        ])

        if not has_data:

            st.info(
                "لم يتم جمع متطلبات بعد. ابدئي المحادثة أولاً."
                if is_ar else
                "No requirements have been collected yet. Start the conversation first."
            )

        else:

            st.success(
                "تم تجهيز مستند متطلبات مشروعك بنجاح! 🎉"
                if is_ar else
                "Your project requirements document is ready! 🎉"
            )

            project_name = overview.get(
                "name",
                "غير محدد" if is_ar else "Not specified"
            )

            st.markdown(
                f"**اسم المشروع:** {project_name}"
                if is_ar else
                f"**Project Name:** {project_name}"
            )

            st.markdown(
                "يمكنك تحميل المستند بصيغة PDF أو Markdown."
                if is_ar else
                "You can download your document as PDF or Markdown."
            )

            # إنشاء ملف Markdown
            markdown_file = generate_srs_markdown(
                data,
                language
            )

            # إنشاء ملف PDF
            try:

                pdf_file = generate_srs_pdf(
                    data,
                    language
                )

                pdf_error = None

            except Exception as error:

                pdf_file = None
                pdf_error = error

            # أزرار التحميل
            col1, col2 = st.columns(2)

            with col1:

                st.download_button(
                    label=(
                        "⬇️ تحميل مستند SRS بصيغة Markdown"
                        if is_ar else
                        "⬇️ Download SRS as Markdown"
                    ),
                    data=markdown_file.encode("utf-8"),
                    file_name="ReqFlow_AI_SRS.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key="download_srs_markdown"
                )

            with col2:

                if pdf_file is not None:

                    st.download_button(
                        label=(
                            "⬇️ تحميل مستند SRS بصيغة PDF"
                            if is_ar else
                            "⬇️ Download SRS as PDF"
                        ),
                        data=pdf_file,
                        file_name="ReqFlow_AI_SRS.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key="download_srs_pdf"
                    )

                else:

                    st.error(
                        f"حدث خطأ أثناء إنشاء ملف PDF: {pdf_error}"
                        if is_ar else
                        f"Error generating PDF: {pdf_error}"
                    )

    st.markdown(
        '<div class="footer">✦ ReqFlow AI · Built with Streamlit</div>',
        unsafe_allow_html=True
    )