import streamlit as st

from components.notify import show_flash
from components.sidebar import render_sidebar
from components.theme import apply_theme
from database import repository as repo
from database.connection import get_engine, get_mode, load_students
from utils.authentication import current_user, scope_students
from views import (admin_dashboard, login, model_lab, predictions, records_entry, risk_analysis,
                   student_dashboard, student_management, teacher_dashboard, user_management)

st.set_page_config(page_title="EduPredict AI", page_icon="🎓", layout="wide")
apply_theme()


@st.cache_data(ttl=300, show_spinner="Loading data...")
def _data():
    return load_students()


@st.cache_data(ttl=300)
def _totals():
    engine = get_engine()
    return repo.counts(engine) if engine is not None else {}


mode = get_mode()
engine = get_engine()
user = current_user()

if user is None:
    login.render(engine, mode)
    st.stop()

if mode == "demo":
    st.markdown('<div class="demo-banner">Demo mode: synthetic sample data, read-only. '
                'Connect a database to add or edit records.</div>', unsafe_allow_html=True)

page = render_sidebar(user, mode)
show_flash()
data = scope_students(_data(), user)   # role-based row filtering

if page == "My Dashboard":
    student_dashboard.render(data)
elif page == "Overview":
    admin_dashboard.render(data, _totals() if user["role"] == "admin" else None)
elif page == "Dashboard":
    teacher_dashboard.render(data)
elif page == "Students":
    student_management.render(data, engine)
elif page == "Records Entry":
    records_entry.render(data, engine)
elif page == "Predictions":
    predictions.render(data, engine)
elif page == "Risk Analysis":
    risk_analysis.render(data)
elif page == "Model Lab":
    model_lab.render()
elif page == "User Management":
    user_management.render(engine)
else:
    st.title(page)
    st.info("This module is built in a later phase.")
