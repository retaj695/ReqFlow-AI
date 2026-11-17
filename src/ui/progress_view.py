import streamlit as st
import json

from ui.language_manager import get_text


def calculate_progress(data):

    overview = data.get("project_overview", {})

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

    return percentage


def render_requirements_summary(data, language="العربية"):

    st.subheader(
        "📋 " + get_text("summary", language)
    )

    overview = data.get("project_overview", {})

    st.markdown(
        "#### " + get_text("overview", language)
    )

    st.write(
        overview.get("name") or get_text("empty", language)
    )

    st.write(
        overview.get("description") or get_text("empty", language)
    )

    sections = [
        ("stakeholders", "stakeholders"),
        ("functional_requirements", "functional"),
        ("non_functional_requirements", "non_functional"),
        ("technical_constraints", "constraints"),
    ]

    for field, label in sections:

        with st.expander(get_text(label, language)):

            items = data.get(field, [])

            if items:
                for item in items:
                    if isinstance(item, dict):
                        st.write(
                            json.dumps(item, ensure_ascii=False)
                        )
                    else:
                        st.write("•", item)
            else:
                st.caption(get_text("empty", language))

    for field, label in [
        ("missing_fields", "missing"),
        ("open_questions", "open_questions")
    ]:

        with st.expander(get_text(label, language)):

            items = data.get(field, [])

            if items:
                for item in items:
                    st.write("•", item)
            else:
                st.caption(get_text("empty", language))