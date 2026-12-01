# app.py
# Author: Rayan Benjelloun

import streamlit as st

from agent import SupportChatbot
from database import (
    approve_request,
    create_tables,
    list_sales,
    reject_request,
    sales_by_department,
    set_sale_amount,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import GroceryTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model selected in the sidebar."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Display chat text with literal dollar signs."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Corner Fresh Market")

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "Keyword mode supports sales lookups. Use the course model to request corrections."
)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Corner Fresh Market", INSTRUCTIONS, GroceryTools(DB_FILE), KeywordModel()
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input("Ask about department sales or request a correction")
    if user_message:
        with st.spinner("Looking up your request..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if not waiting:
        st.write("Nothing is waiting.")

    for request in waiting:
        request_id = request["request_id"]
        sale_id = request["sale_id"]
        proposed_cents = request["proposed_amount_cents"]

        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {request_id}: set sale {sale_id} to {proposed_cents:,} cents"
        )

        if approve_col.button("Approve", key=f"approve_{request_id}"):
            st.session_state.notice = approve_request(DB_FILE, request_id)
            st.rerun()

        if reject_col.button("Reject", key=f"reject_{request_id}"):
            st.session_state.notice = reject_request(DB_FILE, request_id)
            st.rerun()

    st.subheader("Daily sales records")
    sales = list_sales(DB_FILE)
    st.dataframe(sales)

    st.subheader("Sales by department")
    st.dataframe(sales_by_department(DB_FILE))

    st.subheader("Edit a sales record")
    if sales:
        sales_by_id = {sale["sale_id"]: sale for sale in sales}
        sale_id = st.selectbox("Sale ID", list(sales_by_id))
        sale = sales_by_id[sale_id]
        st.caption(f"{sale['department']} · {sale['sales_date']}")

        with st.form("edit_sale"):
            amount_cents = st.number_input(
                "Sales amount in cents",
                min_value=0,
                value=sale["amount_cents"],
                step=1,
                key=f"amount_{sale_id}",
            )
            if st.form_submit_button("Save"):
                set_sale_amount(DB_FILE, sale_id, amount_cents)
                st.session_state.notice = f"Sale {sale_id} updated."
                st.rerun()
    else:
        st.write("No sales records to edit.")
