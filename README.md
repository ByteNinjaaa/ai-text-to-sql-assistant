# AI Text-to-SQL Assistant

🚀 **[Live Demo](https://ai-text-to-sql-assistant.streamlit.app/)** | **[GitHub Repository](https://github.com/ByteNinjaaa/ai-text-to-sql-assistant)**

An AI-powered application that converts natural language questions into SQL queries and retrieves results from a SQLite database.

Users can ask questions in simple English, and the application uses Gemini AI to generate SQL, validate the query, execute it safely, and display results in an interactive dashboard.

## Features

- Convert natural language questions into SQLite queries.
- Use Gemini AI for SQL generation.
- Retrieve database schema and sample records automatically.
- Validate generated SQL using SQLGlot.
- Allow only read-only SELECT queries.
- Execute queries through a read-only SQLite connection.
- Automatically retry once when a generated query fails.
- Display results using Pandas and Streamlit.
- Visualize suitable query results with bar charts.
- Download query results as CSV.
- Maintain query history during the session.
- Display database statistics.

## Technology Stack

- Python
- SQLite
- Gemini AI
- OpenAI Python SDK
- SQLGlot
- Pandas
- Streamlit

## Project Structure

```text
text-to-sql-assistant/
│
├── common/
│   ├── __init__.py
│   └── llm.py
│
├── p06_text_to_sql/
│   ├── __init__.py
│   ├── app.py
│   ├── core.py
│   └── data_gen.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── shop.db
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd text-to-sql-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the following variables:

```env
LLM_API_KEY=your_gemini_api_key
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=your_supported_gemini_model
```

Never commit your `.env` file or expose your API key.

### 5. Generate the sample database (optional)

```bash
python p06_text_to_sql/data_gen.py
```

This generates a synthetic shop database containing customers, products, orders, and order items.

### 6. Run the application

```bash
python -m streamlit run p06_text_to_sql/app.py
```

## Database Overview

The application uses a sample SQLite shop database with four tables:

- `customers`
- `products`
- `orders`
- `order_items`

The database contains synthetic demonstration data.

## Query Safety

- Generated SQL is parsed and validated before execution.
- Only a single read-only SELECT query is accepted.
- Destructive and administrative SQL statements are rejected.
- Queries execute through a read-only SQLite connection.
- Results are limited to a maximum of 500 rows.

These checks reduce the risk of unintended database modifications; they do not guarantee protection against every possible SQL attack.

## Example Questions

- How many orders are there?
- Show me the top 5 most expensive products.
- What is the total revenue from all orders?
- Show me all customers from Hyderabad.

## Future Improvements

- Support additional database systems.
- Add user authentication and query access controls.
- Improve SQL accuracy evaluation with a dedicated test dataset.
- Add more visualization options.

## Author

Developed as a hands-on AI and full-stack development project.