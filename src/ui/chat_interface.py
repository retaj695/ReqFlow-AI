import streamlit as st
import html

from ui.language_manager import get_text
from ui.error_handler import validate_message


def initialize_chat():

    if "messages" not in st.session_state:
        st.session_state.messages = []


def render_chat_interface(language="العربية"):

    initialize_chat()

    is_ar = language == "العربية"

    direction = "rtl" if is_ar else "ltr"

    # =====================================
    # CHAT DESIGN
    # =====================================

    st.markdown("""
    <style>

    .chat-header {
        background: linear-gradient(
            120deg,
            rgba(124,58,237,0.18),
            rgba(37,99,235,0.13)
        );
        border: 1px solid rgba(167,139,250,0.2);
        border-radius: 18px;
        padding: 22px;
        margin-bottom: 22px;
    }

    .chat-title {
        color: #DDD6FE;
        font-size: 23px;
        font-weight: 800;
    }

    .chat-subtitle {
        color: #A5A5C5;
        font-size: 13px;
        margin-top: 6px;
    }

    .welcome-box {
        background: linear-gradient(
            135deg,
            rgba(124,58,237,0.17),
            rgba(37,99,235,0.10)
        );
        border: 1px solid rgba(167,139,250,0.22);
        border-radius: 20px;
        padding: 30px 22px;
        text-align: center;
        margin: 25px 0;
    }

    .welcome-icon {
        font-size: 42px;
        margin-bottom: 12px;
    }

    .welcome-title {
        color: #DDD6FE;
        font-size: 21px;
        font-weight: 800;
    }

    .welcome-text {
        color: #B6B6D0;
        font-size: 14px;
        line-height: 1.9;
        margin-top: 10px;
    }

    .message-row {
        display: flex;
        gap: 12px;
        margin: 17px 0;
        align-items: flex-start;
    }

    .message-avatar {
        min-width: 38px;
        height: 38px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 19px;
    }

    .user-avatar {
        background: linear-gradient(
            135deg, #7C3AED, #4F46E5
        );
    }

    .ai-avatar {
        background: linear-gradient(
            135deg, #2563EB, #06B6D4
        );
    }

    .message-content {
        background: rgba(255,255,255,0.045);
        border: 1px solid rgba(255,255,255,0.09);
        border-radius: 5px 17px 17px 17px;
        padding: 14px 17px;
        color: #E9E7FF;
        line-height: 1.9;
        font-size: 14px;
        max-width: 85%;
        overflow-wrap: anywhere;
        white-space: pre-wrap;
    }

    .user-message {
        background: linear-gradient(
            120deg,
            rgba(124,58,237,0.24),
            rgba(79,70,229,0.18)
        );
        border-color: rgba(167,139,250,0.2);
    }

    .message-label {
        color: #A5A5C5;
        font-size: 11px;
        margin-bottom: 5px;
    }

    .chat-tip {
        color: #9293B1;
        text-align: center;
        font-size: 12px;
        margin: 15px 0;
    }

    [data-testid="stChatInput"] {
        border: 1px solid rgba(167,139,250,0.35);
        border-radius: 16px;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #8B5CF6;
        box-shadow: 0 0 15px rgba(124,58,237,0.15);
    }

    </style>
    """, unsafe_allow_html=True)

    # =====================================
    # CHAT HEADER
    # =====================================

    if is_ar:
        title = "مساحة المحادثة الذكية"
        subtitle = "حوّلي فكرة مشروعك إلى متطلبات واضحة ومنظمة"
    else:
        title = "AI Conversation Space"
        subtitle = "Transform your project idea into clear requirements"

    st.markdown(
        f"""
        <div class="chat-header" dir="{direction}">
            <div class="chat-title">💬 {title}</div>
            <div class="chat-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =====================================
    # EMPTY STATE
    # =====================================

    if not st.session_state.messages:

        if is_ar:
            welcome_title = "مرحباً بك في ReqFlow AI ✨"
            welcome_text = (
                "ابدئي بوصف فكرة مشروعك، وسنساعدك على "
                "تنظيم المتطلبات وفهم تفاصيل النظام خطوة بخطوة."
            )
            tip = "💡 نصيحة: اذكري هدف المشروع والمشكلة التي تريدين حلها."
        else:
            welcome_title = "Welcome to ReqFlow AI ✨"
            welcome_text = (
                "Start by describing your project idea. "
                "We will help organize and understand your "
                "software requirements step by step."
            )
            tip = "💡 Tip: Describe your project goal and the problem it solves."

        st.markdown(
            f"""
            <div class="welcome-box" dir="{direction}">
                <div class="welcome-icon">🤖</div>
                <div class="welcome-title">{welcome_title}</div>
                <div class="welcome-text">{welcome_text}</div>
            </div>
            <div class="chat-tip" dir="{direction}">
                {tip}
            </div>
            """,
            unsafe_allow_html=True
        )

    # =====================================
    # DISPLAY MESSAGES
    # =====================================

    for message in st.session_state.messages:

        is_user = message["role"] == "user"

        avatar = "👤" if is_user else "🤖"

        sender = (
            ("أنت" if is_ar else "You")
            if is_user
            else ("ReqFlow AI" if is_ar else "ReqFlow AI")
        )

        message_class = (
            "user-message" if is_user else ""
        )

        safe_content = html.escape(
            str(message["content"])
        )

        st.markdown(
            f"""
            <div class="message-row" dir="{direction}">
                <div class="message-avatar {'user-avatar' if is_user else 'ai-avatar'}">
                    {avatar}
                </div>
                <div>
                    <div class="message-label">{sender}</div>
                    <div class="message-content {message_class}">
                        {safe_content}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # =====================================
    # CHAT INPUT
    # =====================================

    placeholder = get_text("input_placeholder", language)

    prompt = st.chat_input(placeholder)

    if prompt is not None:

        if not validate_message(prompt, language):
            return

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        # Temporary response until LLM integration
        if is_ar:

            response = (
                "تم استلام فكرتك بنجاح! ✨\n\n"
                "سيتم تحليلها واستخراج المتطلبات "
                "بعد ربط محرك الذكاء الاصطناعي."
            )

        else:

            response = (
                "Your project idea has been received! ✨\n\n"
                "It will be analyzed after connecting "
                "the AI requirements engine."
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()
        