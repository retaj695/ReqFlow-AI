import streamlit as st


def show_error(message, language="العربية"):
    st.error(message, icon="🚨")


def validate_message(message, language="العربية"):
    if not isinstance(message, str) or not message.strip():

        if language == "العربية":
            show_error("يرجى كتابة رسالة قبل الإرسال.")
        else:
            show_error("Please enter a message before sending.")

        return False

    return True


def show_success(message):
    st.success(message)


def show_warning(message):
    st.warning(message)