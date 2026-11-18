import streamlit as st
import re

from ui.language_manager import get_text
from ui.error_handler import validate_message
from llm.information_extractor import InformationExtractor


# =====================================
# SESSION INITIALIZATION
# =====================================

def initialize_chat():

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "requirement_data" not in st.session_state:
        st.session_state.requirement_data = None

    if "requirement_extractor" not in st.session_state:
        st.session_state.requirement_extractor = InformationExtractor(
            prompt_type="improved"
        )


# =====================================
# NORMALIZE USER MESSAGE
# =====================================

def normalize_message(message):

    message = message.strip().lower()

    # Remove Arabic diacritics
    message = re.sub(r"[\u064B-\u065F\u0670]", "", message)

    # Normalize Arabic letters
    message = message.replace("أ", "ا")
    message = message.replace("إ", "ا")
    message = message.replace("آ", "ا")
    message = message.replace("ى", "ي")

    # Remove punctuation
    message = re.sub(r"[!؟?.,،؛:]+", "", message)

    # Remove extra spaces
    message = re.sub(r"\s+", " ", message)

    return message.strip()


# =====================================
# GREETINGS AND DAILY CONVERSATION
# =====================================

def get_special_response(message, is_ar):

    normalized = normalize_message(message)

    responses = {

        # Greetings
        "السلام": (
            "وعليكم السلام ورحمة الله وبركاته! 🌷 أهلًا بك في ReqFlow AI. كيف أقدر أساعدك؟",
            "Hello! 👋 Welcome to ReqFlow AI. How can I help you?"
        ),

        "السلام عليكم": (
            "وعليكم السلام ورحمة الله وبركاته! 🌷 كيف أقدر أساعدك اليوم؟",
            "Hello! 👋 How can I help you today?"
        ),

        "سلام": (
            "أهلًا وسهلًا! كيف أقدر أساعدك اليوم؟ 😊",
            "Hi! How can I help you today? 😊"
        ),

        "هلا": (
            "يا هلا فيك! نورت ReqFlow AI ✨",
            "Hey! Welcome to ReqFlow AI! ✨"
        ),

        "اهلا": (
            "أهلًا بك! سعيدة بوجودك معنا 🌷",
            "Welcome! Happy to have you here. 🌷"
        ),

        "اهلين": (
            "أهلين وسهلين! كيف أقدر أساعدك؟",
            "Hello there! How can I help you?"
        ),

        "مرحبا": (
            "مرحبًا بك! كيف أقدر أساعدك في مشروعك؟",
            "Hello! How can I help with your project?"
        ),

        "هاي": (
            "هاي! 👋 كيف حالك؟",
            "Hi there! 👋 How are you?"
        ),

        "هالو": (
            "أهلًا! وش حابة نشتغل عليه اليوم؟",
            "Hello! What would you like to work on today?"
        ),

        "hello": (
            "مرحبًا! أهلًا بك في ReqFlow AI 🌷",
            "Hello! Welcome to ReqFlow AI 🌷"
        ),

        "hi": (
            "أهلًا! كيف أقدر أساعدك؟",
            "Hi! How can I help you?"
        ),

        "hey": (
            "هلا فيك! 😊",
            "Hey there! 😊"
        ),

        # Morning and evening
        "صباح الخير": (
            "صباح النور والسرور! ☀️ أتمنى لك يومًا جميلًا. كيف أساعدك؟",
            "Good morning! ☀️ Hope you have a wonderful day. How can I help?"
        ),

        "صباح النور": (
            "صباحك جميل ومليء بالإنجاز! ☀️",
            "Good morning! Wishing you a productive day! ☀️"
        ),

        "مساء الخير": (
            "مساء النور! 🌙 أهلًا بك، كيف أقدر أساعدك؟",
            "Good evening! 🌙 How can I help you?"
        ),

        "مساء النور": (
            "مساء الورد! 🌷",
            "Good evening! 🌷"
        ),

        "good morning": (
            "صباح النور! ☀️",
            "Good morning! ☀️ How can I help you?"
        ),

        "good evening": (
            "مساء النور! 🌙",
            "Good evening! 🌙"
        ),

        # Thanks
        "شكرا": (
            "العفو! 🌷 سعيدة بمساعدتك. هل عندك أي تفاصيل إضافية عن مشروعك؟",
            "You're welcome! 🌷 Happy to help. Do you have more project details?"
        ),

        "شكرا لك": (
            "العفو، هذا واجبي! 💜",
            "You're very welcome! 💜"
        ),

        "مشكور": (
            "العفو! الله يعافيك 🌷",
            "You're welcome! Happy to help!"
        ),

        "مشكورة": (
            "العفو! سعيدة بمساعدتك 🌷",
            "You're welcome! Happy to help! 🌷"
        ),

        "يعطيك العافية": (
            "الله يعافيك ويسعدك! 💜",
            "Thank you! I appreciate it! 💜"
        ),

        "thank you": (
            "العفو! 🌷",
            "You're very welcome! 🌷"
        ),

        "thanks": (
            "العفو! سعيدة بمساعدتك.",
            "You're welcome! Happy to help."
        ),

        "thank u": (
            "العفو! 💜",
            "You're welcome! 💜"
        ),

        "thx": (
            "العفو! 💜",
            "You're welcome! 💜"
        ),

        # Asking how the assistant is
        "كيف حالك": (
            "أنا بخير، شكرًا لسؤالك! 💜 كيف أقدر أساعدك؟",
            "I'm doing well, thanks for asking! 💜 How can I help?"
        ),

        "كيفك": (
            "بخير دامك بخير! 😊 وش نقدر ننجز اليوم؟",
            "I'm doing great! 😊 What can we work on today?"
        ),

        "how are you": (
            "أنا بخير، شكرًا لسؤالك! 💜",
            "I'm doing great, thanks for asking! 💜"
        ),

        # Goodbye
        "مع السلامة": (
            "مع السلامة! سعدنا بمساعدتك، وبالتوفيق في مشروعك! ✨",
            "Goodbye! It was a pleasure helping you. Good luck! ✨"
        ),

        "الى اللقاء": (
            "إلى اللقاء! ننتظرك مرة ثانية 🌷",
            "See you again! Take care. 🌷"
        ),

        "باي": (
            "باي! يومك سعيد 💜",
            "Bye! Have a wonderful day! 💜"
        ),

        "bye": (
            "مع السلامة! 💜",
            "Goodbye! Take care! 💜"
        ),

        "goodbye": (
            "إلى اللقاء! 🌷",
            "Goodbye! See you again! 🌷"
        ),

        # Apologies
        "اسف": (
            "ولا يهمك أبدًا! 😊 كيف أقدر أساعدك؟",
            "No worries at all! 😊 How can I help?"
        ),

        "اعتذر": (
            "لا داعي للاعتذار! أنا هنا لمساعدتك. 💜",
            "No need to apologize! I'm here to help. 💜"
        ),

        "sorry": (
            "لا بأس أبدًا! 😊",
            "No worries at all! 😊"
        ),

        # Help
        "ساعدني": (
            "بكل سرور! 💜 أخبريني وش تحتاجين، وبساعدك خطوة بخطوة.",
            "Of course! 💜 Tell me what you need, and I'll help step by step."
        ),

        "ممكن تساعدني": (
            "أكيد! أنا هنا لمساعدتك. وش الموضوع؟",
            "Of course! I'm here to help. What's the matter?"
        ),

        "help me": (
            "بكل سرور! أخبريني كيف أقدر أساعدك.",
            "Of course! Tell me how I can help."
        ),

        "can you help me": (
            "بالتأكيد! وش تحتاج؟",
            "Absolutely! What do you need help with?"
        )
    }

    if normalized in responses:
        return responses[normalized][0 if is_ar else 1]

    return None


# =====================================
# CONVERT REQUIREMENT DATA
# =====================================

def convert_to_dict(data):

    if hasattr(data, "model_dump"):
        return data.model_dump()

    if hasattr(data, "dict"):
        return data.dict()

    if isinstance(data, dict):
        return data

    return {}


# =====================================
# GET FOLLOW-UP QUESTION
# =====================================

def get_follow_up_question(result, is_ar):

    questions = result.get("open_questions", [])

    if questions:
        question = questions[0]

        if isinstance(question, dict):
            question = (
                question.get("question")
                or question.get("description")
                or question.get("text")
            )

        if question:
            return str(question)

    missing_fields = result.get("missing_fields", [])

    if missing_fields:

        first_missing = missing_fields[0]

        if isinstance(first_missing, dict):
            first_missing = (
                first_missing.get("field")
                or first_missing.get("name")
                or first_missing.get("description")
                or ""
            )

        if first_missing:

            if is_ar:
                return f"ممكن توضحين لي أكثر عن {first_missing}؟"
            else:
                return f"Could you tell me more about {first_missing}?"

    return (
        "هل تودين إضافة تفاصيل أخرى عن المشروع؟"
        if is_ar
        else "Would you like to add more project details?"
    )


# =====================================
# CREATE FRIENDLY AI RESPONSE
# =====================================

def create_friendly_response(result, is_ar):

    overview = result.get("project_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    project_name = overview.get("name", "")
    description = overview.get("description", "")

    functional = result.get("functional_requirements", [])
    non_functional = result.get("non_functional_requirements", [])

    if not isinstance(functional, list):
        functional = []

    if not isinstance(non_functional, list):
        non_functional = []

    if is_ar:

        response = "فهمت عليك! ✨\n\n"

        if project_name:
            response += f"**اسم المشروع:** {project_name}\n\n"

        if description:
            response += f"**فكرة المشروع:** {description}\n\n"

        response += (
            "بدأت بتنظيم متطلبات مشروعك وحفظ المعلومات "
            "المستخرجة. يمكنك مراجعتها في قسم ملخص المتطلبات. 📋\n\n"
        )

        if functional:
            response += (
                f"تم استخراج {len(functional)} متطلب وظيفي.\n"
            )

        if non_functional:
            response += (
                f"وتم استخراج {len(non_functional)} متطلب غير وظيفي.\n"
            )

        response += "\n" + get_follow_up_question(result, is_ar)

    else:

        response = "I understand! ✨\n\n"

        if project_name:
            response += f"**Project name:** {project_name}\n\n"

        if description:
            response += f"**Project idea:** {description}\n\n"

        response += (
            "I've started organizing your project requirements "
            "and saved the extracted information. You can review it "
            "in the requirements summary section. 📋\n\n"
        )

        if functional:
            response += (
                f"Extracted {len(functional)} functional requirements.\n"
            )

        if non_functional:
            response += (
                f"Extracted {len(non_functional)} non-functional requirements.\n"
            )

        response += "\n" + get_follow_up_question(result, is_ar)

    return response


# =====================================
# CHAT INTERFACE
# =====================================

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
    # WELCOME SCREEN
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
                "We will help organize your software requirements."
            )
            tip = "💡 Tip: Describe your project goal and the problem it solves."

        st.markdown(
            f"""
            <div class="welcome-box" dir="{direction}">
                <div class="welcome-icon">🤖</div>
                <div class="welcome-title">{welcome_title}</div>
                <div class="welcome-text">{welcome_text}</div>
            </div>
            <p style="text-align:center;color:#9293B1;font-size:12px;">
                {tip}
            </p>
            """,
            unsafe_allow_html=True
        )

    # =====================================
    # DISPLAY CHAT HISTORY
    # =====================================

    for message in st.session_state.messages:

        role = message["role"]

        avatar = "👤" if role == "user" else "🤖"

        with st.chat_message(role, avatar=avatar):
            st.markdown(message["content"])

    # =====================================
    # CHAT INPUT
    # =====================================

    placeholder = get_text("input_placeholder", language)

    prompt = st.chat_input(placeholder)

    if prompt is None:
        return

    if not validate_message(prompt, language):
        return

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # =====================================
    # HANDLE DAILY CONVERSATION
    # =====================================

    special_response = get_special_response(prompt, is_ar)

    if special_response is not None:

        st.session_state.messages.append({
            "role": "assistant",
            "content": special_response
        })

        st.rerun()
        return

    # =====================================
    # AI REQUIREMENTS EXTRACTION
    # =====================================

    try:

        with st.spinner(
            "جاري تحليل فكرتك..." if is_ar
            else "Analyzing your idea..."
        ):

            # Get previously saved project information
            current_data = (
                st.session_state.get("requirement_data")
                or st.session_state.get("requirements_data")
                or {}
            )

            # Extract new information with previous project context
            requirement_data, correction = (
                st.session_state.requirement_extractor.extract_requirements(
                    user_message=prompt,
                    current_data=current_data
                )
            )

        result = convert_to_dict(requirement_data)

        # Save updated project information
        st.session_state.requirement_data = result
        st.session_state.requirements_data = result

        # Create friendly response
        response = create_friendly_response(result, is_ar)

    except Exception as error:

        print(f"Requirements extraction error: {error}")

        if is_ar:
            response = (
                "عذرًا، واجهنا مشكلة أثناء تحليل فكرتك. "
                "تأكدي من اتصال الخدمة وحاولي مرة أخرى. 🌷"
            )

        else:
            response = (
                "Sorry, an error occurred while analyzing your idea. "
                "Please check the service connection and try again. 🌷"
            )

    # =====================================
    # SAVE AI RESPONSE
    # =====================================

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()