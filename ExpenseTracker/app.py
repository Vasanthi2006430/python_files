import streamlit as st
from datetime import date

from ai import is_ai_error
from backend import (
    chat_with_expensewise,
    create_expense,
    extract_receipt_fields,
    get_dashboard_data,
    load_chat_history,
)
from db import DatabaseError


st.set_page_config(page_title="ExpenseWise", page_icon="💰")
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #faf5ff 0%, #fdf2f8 55%, #f5f3ff 100%);
        color: #3b0764;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ede9fe 0%, #fce7f3 100%);
    }

    [data-testid="stSidebar"] * {
        color: #3b0764 !important;
    }

    [data-testid="stSidebar"] .stRadio > div {
        background: rgba(124, 58, 237, 0.10);
        border-radius: 12px;
        padding: 8px;
    }

    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] span,
    [data-testid="stAppViewContainer"] div,
    [data-testid="stAppViewContainer"] input,
    [data-testid="stAppViewContainer"] textarea {
        color: #3b0764 !important;
    }

    h1, h2, h3 {
        color: #581c87 !important;
    }

    .stCaptionContainer,
    [data-testid="stCaptionContainer"] {
        color: #7e22ce !important;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        background: linear-gradient(90deg, #7c3aed 0%, #db2777 100%);
        color: #2e1065 !important;
        border: 0;
        border-radius: 12px;
        font-weight: 700;
        padding: 0.55rem 1.2rem;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: linear-gradient(90deg, #6d28d9 0%, #be185d 100%);
        border: 0;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #ede9fe 0%, #fce7f3 100%);
        border: 1px solid #d8b4fe;
        border-radius: 16px;
        padding: 1rem;
        box-shadow: 0 6px 18px rgba(126, 34, 206, 0.12);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: #581c87 !important;
    }

    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTextArea textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTextArea"] textarea {
        background-color: #e0f7ff !important;
        color: #2e1065 !important;
        -webkit-text-fill-color: #2e1065 !important;
        caret-color: #0284c7 !important;
        border-color: #38bdf8 !important;
        border-radius: 10px;
    }

    .stTextInput input:focus,
    .stNumberInput input:focus,
    .stDateInput input:focus,
    .stTextArea textarea:focus,
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stDateInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        background-color: #bae6fd !important;
        color: #2e1065 !important;
        -webkit-text-fill-color: #2e1065 !important;
        border-color: #0284c7 !important;
        box-shadow: 0 0 0 2px rgba(2, 132, 199, 0.22) !important;
    }

    [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stTextArea"] [data-baseweb="textarea"] {
        background-color: #e0f7ff !important;
        border-color: #38bdf8 !important;
        border-radius: 10px;
    }

    [data-testid="stForm"] [data-testid="stTextInput"] input,
    [data-testid="stForm"] [data-testid="stNumberInput"] input,
    [data-testid="stForm"] [data-testid="stDateInput"] input,
    [data-testid="stForm"] [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stForm"] [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stForm"] [data-testid="stDateInput"] [data-baseweb="input"] {
        background-color: #e0f7ff !important;
        color: #2e1065 !important;
        -webkit-text-fill-color: #2e1065 !important;
        caret-color: #0284c7 !important;
        border-color: #38bdf8 !important;
        border-radius: 10px;
    }

    [data-testid="stForm"] [data-testid="stTextInput"] input:focus,
    [data-testid="stForm"] [data-testid="stNumberInput"] input:focus,
    [data-testid="stForm"] [data-testid="stDateInput"] input:focus {
        background-color: #bae6fd !important;
        color: #2e1065 !important;
        -webkit-text-fill-color: #2e1065 !important;
        border-color: #0284c7 !important;
        box-shadow: 0 0 0 2px rgba(2, 132, 199, 0.22) !important;
    }

    [data-testid="stFileUploader"],
    [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] button {
        background-color: #e0f7ff !important;
        color: #2e1065 !important;
        border-color: #38bdf8 !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        border-radius: 12px !important;
    }

    [data-testid="stNumberInput"] button,
    [data-testid="stDeployButton"],
    [data-testid="stHeader"] button {
        background-color: #bae6fd !important;
        color: #2e1065 !important;
        border-color: #38bdf8 !important;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #e9d5ff;
        border-radius: 12px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("ExpenseWise – Know Where Your Money Goes")
st.caption("Track sample expenses, ask policy questions, and view monthly trends.")

page = st.sidebar.radio(
    "Choose a page",
    ["Chat", "Receipt & Expense", "Dashboard"],
)

if page == "Chat":
    st.subheader("ExpenseWise chat")
    st.caption("Use sample messages only. No real personal or financial data.")
    session_id = st.text_input(
        "Chat session",
        value="demo-session",
        help="Use the same session name to reload saved messages.",
    )
    user_message = st.text_input(
        "Your question or expense request",
        placeholder="Example: What is the sample expense limit?",
    )

if page == "Chat" and session_id.strip():
    try:
        history = load_chat_history(session_id)
        if history:
            st.caption("Saved conversation")
            for message in history:
                st.chat_message(message["role"]).write(message["content"])
        else:
            st.info("No saved messages yet. Send a sample question to start.")
    except DatabaseError:
        st.error("The database is unavailable. Please try again.")

if page == "Chat" and st.button("Send message", type="primary"):
    if not user_message.strip():
        st.warning("Please enter a message.")
    else:
        try:
            with st.spinner("ExpenseWise is thinking..."):
                reply = chat_with_expensewise(session_id, user_message)
        except (ValueError, DatabaseError) as error:
            st.error(str(error))
        else:
            if is_ai_error(reply):
                st.error(reply)
            else:
                st.chat_message("assistant").write(reply)

if page == "Receipt & Expense":
    st.subheader("Add a receipt expense")
    st.caption("Upload a public sample receipt, review the extracted fields, then save.")
    uploaded_receipt = st.file_uploader(
        "Choose a sample JPG or PNG receipt",
        type=["jpg", "jpeg", "png"],
    )

    if uploaded_receipt:
        signature = (uploaded_receipt.name, uploaded_receipt.size)
        if st.session_state.get("receipt_signature") != signature:
            with st.spinner("Reading the receipt..."):
                result = extract_receipt_fields(
                    uploaded_receipt.getvalue(),
                    uploaded_receipt.type,
                )
            if result["success"]:
                st.session_state["receipt_fields"] = result["fields"]
                st.session_state["receipt_signature"] = signature
                st.success("Receipt read. Check the fields before saving.")
            else:
                st.error(result["error"])

    fields = st.session_state.get(
        "receipt_fields",
        {
            "amount": 0.0,
            "category": "",
            "description": "",
            "expense_date": date.today().isoformat(),
            "source": "receipt",
        },
    )

    with st.form("receipt_form"):
        amount_value = max(0.01, float(fields["amount"]))
        amount = st.number_input(
            "Amount",
            min_value=0.01,
            value=amount_value,
        )
        category = st.text_input(
            "Category",
            value=fields["category"],
            placeholder="Example: Travel",
        )
        description = st.text_input(
            "Description",
            value=fields["description"],
            placeholder="Example: Sample bus fare",
        )
        expense_date = st.date_input(
            "Expense date",
            value=date.fromisoformat(fields["expense_date"]),
        )
        save = st.form_submit_button("Confirm and save expense", type="primary")

    if save:
        result = create_expense(
            amount,
            category,
            description,
            expense_date.isoformat(),
            "receipt",
        )
        if result["success"]:
            st.success(f"Expense saved with ID {result['expense_id']}.")
        else:
            st.error(result["error"])

if page == "Dashboard":
    st.subheader("Monthly dashboard")
    st.caption("Totals are calculated from saved sample expenses.")
    selected_month = st.text_input(
        "Month (YYYY-MM)",
        value=date.today().strftime("%Y-%m"),
    )
    try:
        summary = get_dashboard_data(selected_month)
    except (ValueError, DatabaseError) as error:
        st.error(str(error))
    else:
        st.metric("Monthly total", f"{summary['total']:.2f}")
        if summary["categories"]:
            st.caption("Totals by category")
            st.table(summary["categories"])
            chart_data = summary["categories"]
            bar_chart, pie_chart = st.columns(2)
            with bar_chart:
                st.caption("Bar graph")
                st.vega_lite_chart(
                    chart_data,
                    {
                        "mark": {
                            "type": "bar",
                            "cornerRadiusTopLeft": 6,
                            "cornerRadiusTopRight": 6,
                        },
                        "encoding": {
                            "x": {
                                "field": "category",
                                "type": "nominal",
                                "title": "Category",
                                "axis": {"labelAngle": -45},
                            },
                            "y": {
                                "field": "total",
                                "type": "quantitative",
                                "title": "Total",
                            },
                            "color": {
                                "field": "category",
                                "type": "nominal",
                                "scale": {
                                    "range": [
                                        "#7C3AED",
                                        "#EC4899",
                                        "#A855F7",
                                        "#F472B6",
                                        "#9333EA",
                                        "#DB2777",
                                    ]
                                },
                                "legend": None,
                            },
                            "tooltip": [
                                {"field": "category", "type": "nominal"},
                                {"field": "total", "type": "quantitative"},
                            ],
                        },
                    },
                    use_container_width=True,
                )
            with pie_chart:
                st.caption("Pie chart")
                st.vega_lite_chart(
                    chart_data,
                    {
                        "mark": {"type": "arc", "innerRadius": 45},
                        "encoding": {
                            "theta": {"field": "total", "type": "quantitative"},
                            "color": {
                                "field": "category",
                                "type": "nominal",
                                "scale": {
                                    "range": [
                                        "#7C3AED",
                                        "#EC4899",
                                        "#A855F7",
                                        "#F472B6",
                                        "#9333EA",
                                        "#DB2777",
                                    ]
                                },
                            },
                            "tooltip": [
                                {"field": "category", "type": "nominal"},
                                {"field": "total", "type": "quantitative"},
                            ],
                        },
                    },
                    use_container_width=True,
                )
        else:
            st.info("No expenses were recorded for this month.")
