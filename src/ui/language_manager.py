import streamlit as st

TRANSLATIONS = {
    "العربية": {
        "app_name": "ReqFlow AI",
        "tagline": "من فكرتك إلى متطلبات برمجية منظمة",
        "welcome": "مرحباً بك في ReqFlow AI",
        "welcome_desc": "مساعدك الذكي لتنظيم وتحليل متطلبات مشروعك البرمجي.",
        "chat": "محادثة المشروع",
        "chat_desc": "ابدأ بوصف فكرة مشروعك وسنساعدك في تنظيمها.",
        "input_placeholder": "اكتب فكرة مشروعك هنا...",
        "progress": "تقدم جمع المتطلبات",
        "summary": "ملخص المتطلبات",
        "srs": "مستند SRS",
        "functional": "المتطلبات الوظيفية",
        "non_functional": "المتطلبات غير الوظيفية",
        "stakeholders": "أصحاب المصلحة",
        "constraints": "القيود التقنية",
        "overview": "نظرة عامة على المشروع",
        "language": "لغة الواجهة",
        "home": "الرئيسية",
        "empty": "لم يتم جمع متطلبات بعد.",
        "received": "تم استلام رسالتك بنجاح!",
        "empty_error": "يرجى كتابة رسالة قبل الإرسال.",
        "progress_label": "نسبة اكتمال المعلومات",
        "download": "تحميل مستند SRS",
        "no_data": "لا توجد بيانات كافية لإنشاء مستند SRS حالياً.",
        "open_questions": "الأسئلة المفتوحة",
        "missing": "المعلومات الناقصة",
        "clear": "مسح المحادثة",
        "footer": "مساعد هندسة متطلبات البرمجيات",
    },
    "English": {
        "app_name": "ReqFlow AI",
        "tagline": "From your idea to structured software requirements",
        "welcome": "Welcome to ReqFlow AI",
        "welcome_desc": "Your intelligent assistant for organizing software requirements.",
        "chat": "Project Conversation",
        "chat_desc": "Describe your project idea to start organizing its requirements.",
        "input_placeholder": "Describe your project idea here...",
        "progress": "Requirements Collection Progress",
        "summary": "Requirements Summary",
        "srs": "SRS Document",
        "functional": "Functional Requirements",
        "non_functional": "Non-Functional Requirements",
        "stakeholders": "Stakeholders",
        "constraints": "Technical Constraints",
        "overview": "Project Overview",
        "language": "Interface Language",
        "home": "Home",
        "empty": "No requirements have been collected yet.",
        "received": "Your message has been received!",
        "empty_error": "Please enter a message before sending.",
        "progress_label": "Information Completion",
        "download": "Download SRS Document",
        "no_data": "There is not enough data to generate an SRS document yet.",
        "open_questions": "Open Questions",
        "missing": "Missing Information",
        "clear": "Clear Conversation",
        "footer": "Software Requirements Assistant",
    }
}


def initialize_language():
    if "language" not in st.session_state:
        st.session_state.language = "العربية"

    return st.session_state.language


def get_text(key, language="العربية"):
    selected = TRANSLATIONS.get(
        language, TRANSLATIONS["العربية"]
    )
    return selected.get(key, key)