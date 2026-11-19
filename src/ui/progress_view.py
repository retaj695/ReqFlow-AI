import streamlit as st
import json

from src.ui.language_manager import get_text

# ==========================================
# SAFE DATA HANDLING
# ==========================================

def safe_list(value):
    """Ensure that a field is displayed as a list."""
    if isinstance(value, list):
        return value

    if value is None or value == "":
        return []

    return [value]


def format_requirement(item):
    """Format extracted requirement data for display."""

    if isinstance(item, dict):
        description = item.get("description", "")
        requirement_id = item.get("id", "")
        priority = item.get("priority", "")

        parts = []

        if requirement_id:
            parts.append(f"**{requirement_id}**")

        if description:
            parts.append(str(description))

        if priority:
            parts.append(f"Priority: {priority}")

        if parts:
            st.markdown(" — ".join(parts))
        else:
            st.json(item)

    else:
        st.write(f"• {item}")


# ==========================================
# CALCULATE PROJECT PROGRESS
# ==========================================

def calculate_progress(data):

    if not isinstance(data, dict):
        data = {}

    overview = data.get("project_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    checks = [
        bool(overview.get("name")),
        bool(overview.get("description")),
        bool(data.get("stakeholders")),
        bool(data.get("functional_requirements")),
        bool(data.get("non_functional_requirements")),
        bool(data.get("technical_constraints")),
    ]

    completed = sum(checks)
    total = len(checks)

    percentage = int((completed / total) * 100)

    return percentage, completed, total


# ==========================================
# RENDER PROJECT PROGRESS
# ==========================================

def render_progress(data, language="العربية"):

    percentage, completed, total = calculate_progress(data)

    st.markdown(
        "### 📊 " + get_text("progress", language)
    )

    st.progress(percentage / 100)

    st.metric(
        get_text("progress_label", language),
        f"{percentage}%",
        delta=f"{completed}/{total}"
    )

    if language == "العربية":
        if percentage == 100:
            st.success("اكتملت جميع المعلومات الأساسية! 🎉")
        elif percentage > 0:
            st.info("ممتاز! استمري في إضافة تفاصيل المشروع.")
        else:
            st.caption("ابدئي بوصف مشروعك لجمع المتطلبات.")
    else:
        if percentage == 100:
            st.success("All basic information is complete! 🎉")
        elif percentage > 0:
            st.info("Great! Keep adding project details.")
        else:
            st.caption("Start describing your project to collect requirements.")

    return percentage


# ==========================================
# RENDER REQUIREMENTS SUMMARY
# ==========================================

def render_requirements_summary(data, language="العربية"):

    if not isinstance(data, dict):
        data = {}

    is_ar = language == "العربية"

    empty_text = (
        "لم تتم إضافة معلومات بعد."
        if is_ar else
        "No information has been added yet."
    )

    st.subheader(
        "📋 " + get_text("summary", language)
    )

    # --------------------------------------
    # PROJECT OVERVIEW
    # --------------------------------------

    overview = data.get("project_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    st.markdown(
        "#### " + get_text("overview", language)
    )

    project_name = overview.get("name", "")
    project_description = overview.get("description", "")

    st.markdown(
        f"**{'اسم المشروع' if is_ar else 'Project Name'}**"
    )

    if project_name:
        st.write(project_name)
    else:
        st.caption(empty_text)

    st.markdown(
        f"**{'وصف المشروع' if is_ar else 'Project Description'}**"
    )

    if project_description:
        st.write(project_description)
    else:
        st.caption(empty_text)

    st.divider()

    # --------------------------------------
    # REQUIREMENTS SECTIONS
    # --------------------------------------

    sections = [
        (
            "stakeholders",
            "stakeholders"
        ),
        (
            "functional_requirements",
            "functional"
        ),
        (
            "non_functional_requirements",
            "non_functional"
        ),
        (
            "technical_constraints",
            "constraints"
        ),
    ]

    for field, label in sections:

        items = safe_list(data.get(field, []))

        with st.expander(
            f"{get_text(label, language)} ({len(items)})"
        ):

            if items:
                for item in items:
                    format_requirement(item)
            else:
                st.caption(empty_text)

    # --------------------------------------
    # MISSING FIELDS
    # --------------------------------------

    with st.expander(
        "المعلومات الناقصة" if is_ar else "Missing Information"
    ):

        missing_items = safe_list(
            data.get("missing_fields", [])
        )

        if missing_items:
            for item in missing_items:
                if isinstance(item, dict):
                    st.json(item)
                else:
                    st.write(f"• {item}")
        else:
            st.caption(
                "لا توجد معلومات ناقصة مسجلة."
                if is_ar else
                "No missing information recorded."
            )

    # --------------------------------------
    # OPEN QUESTIONS
    # --------------------------------------

    with st.expander(
        "الأسئلة المفتوحة" if is_ar else "Open Questions"
    ):

        questions = safe_list(
            data.get("open_questions", [])
        )

        if questions:
            for question in questions:
                if isinstance(question, dict):
                    st.json(question)
                else:
                    st.write(f"• {question}")
        else:
            st.caption(
                "لا توجد أسئلة مفتوحة حاليًا."
                if is_ar else
                "There are no open questions currently."
            )