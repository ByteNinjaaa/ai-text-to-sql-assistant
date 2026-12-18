import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd

from p06_text_to_sql.core import answer_question, get_database_stats

# Initialize query history
if "query_history" not in st.session_state:
    st.session_state.query_history = []



# Page configuration
st.set_page_config(
    page_title="AI Text-to-SQL Assistant",
    page_icon="🤖",
    layout="wide"
)

# Sidebar
with st.sidebar:
    st.title("🤖 AI SQL Assistant")

    st.write("AI-powered database querying tool.")

    st.divider()

    st.subheader("About")
    st.write(
        "Convert natural language questions "
        "into SQL queries using Gemini AI."
    )

    st.subheader("Technology Stack")

    st.write("""
    - Python
    - SQLite
    - Gemini AI
    - Pandas
    - Streamlit
    """)
    st.divider()

    st.subheader("📊 Database Overview")

    stats = get_database_stats()

    st.metric("Total Customers", stats["customers"])
    st.metric("Total Products", stats["products"])
    st.metric("Total Orders", stats["orders"])

    st.divider()

    st.caption("Project: Text-to-SQL Assistant")
    st.caption("Version: 1.0")
    st.divider()
    if st.button("🗑️ Clear Query History", width="stretch"):
        st.session_state.query_history = []
        st.success("Query history cleared!")
    st.divider()


# Application heading
st.title("🤖 AI Text-to-SQL Assistant")

st.write(
    "Ask questions about your shop database in simple English. "
    "Gemini will generate SQL and retrieve the results."
)

st.divider()

# Example questions
st.subheader("Try these example questions")

examples = [
    "Show me the top 5 most expensive products",
    "How many orders are there?",
    "What is the total revenue from all orders?",
    "Show me all customers from Hyderabad"
]

selected_example = st.selectbox(
    "Choose an example question",
    ["Select an example..."] + examples
)

# User input
question = st.text_input(
    "Enter your question",
    placeholder="Example: Show me the top 5 most expensive products"
)

if selected_example != "Select an example..." and not question:
    question = selected_example

# Generate SQL button
if st.button("Generate SQL", type="primary"):

    if not question.strip():
        st.warning("Please enter a question first.")

    else:
        try:
            with st.spinner("Gemini is generating your SQL..."):
                sql, df = answer_question(question)
                                
            # Save successful query to history
            st.session_state.query_history.append({
            "question": question,
            "sql": sql
            })
            
            # Display generated SQL
            st.subheader("Generated SQL")
            st.code(sql, language="sql")

            # Display summary metrics
            st.subheader("Result Summary")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Rows Returned", len(df))

            with col2:
                st.metric("Columns Returned", len(df.columns))

            # Display results
            st.subheader("Query Results")
            st.dataframe(df, width="stretch")

            st.success(
                f"Query executed successfully! "
                f"{len(df)} rows returned."
            )

            # Download results
            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Results as CSV",
                data=csv_data,
                file_name="query_results.csv",
                mime="text/csv"
            )

            # Display chart when suitable
            if len(df.columns) >= 2 and len(df) > 0:

                numeric_columns = df.select_dtypes(
                    include="number"
                ).columns.tolist()

                text_columns = df.select_dtypes(
                    exclude="number"
                ).columns.tolist()

                if numeric_columns and text_columns:
                    st.subheader("Data Visualization")

                    chart_data = df.set_index(
                        text_columns[0]
                    )[numeric_columns[0]]

                    st.bar_chart(chart_data)

        except Exception as error:
            st.error(f"Something went wrong: {error}")
# Query History
st.divider()
st.subheader("📜 Query History")

if st.session_state.query_history:

    for index, item in enumerate(
        reversed(st.session_state.query_history),
        start=1
    ):
        with st.expander(f"Question {index}: {item['question']}"):
            st.code(item["sql"], language="sql")

else:
    st.info("No previous queries yet. Ask your first question!")
# Footer
st.divider()

st.caption(
    "Built with Python, SQLite, Gemini AI and Streamlit."
)
