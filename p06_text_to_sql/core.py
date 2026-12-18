import pandas as pd
import sqlite3
import sqlglot
from pathlib import Path
from common.llm import ask_llm
from sqlglot import exp

DB_PATH = Path(__file__).resolve().parents[1] / "shop.db"

def get_database_stats():
    """Return basic statistics about the shop database."""

    db_uri = f"{DB_PATH.as_uri()}?mode=ro"
    con = sqlite3.connect(db_uri, uri=True)

    try:
        stats = {
            "customers": con.execute(
                "SELECT COUNT(*) FROM customers"
            ).fetchone()[0],

            "products": con.execute(
                "SELECT COUNT(*) FROM products"
            ).fetchone()[0],

            "orders": con.execute(
                "SELECT COUNT(*) FROM orders"
            ).fetchone()[0]
        }

        return stats

    finally:
        con.close()



def get_database_schema():
    """Read table structures and sample records from SQLite."""

    con = sqlite3.connect(DB_PATH)

    try:
        # Find all tables in the database.
        tables = con.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        schema_info = []

        for (table_name,) in tables:
            # Get the CREATE TABLE statement.
            create_statement = con.execute(
                """
                SELECT sql
                FROM sqlite_master
                WHERE type = 'table' AND name = ?
                """,
                (table_name,)
            ).fetchone()[0]

            # Get three sample records.
            sample_rows = con.execute(
                f'SELECT * FROM "{table_name}" LIMIT 3'
            ).fetchall()

            schema_info.append({
                "table": table_name,
                "create_statement": create_statement,
                "sample_rows": sample_rows
            })

        return schema_info

    finally:
        con.close()




def generate_sql(user_question):
    """Convert a natural-language question into a SQLite SELECT query."""

    schema = get_database_schema()

    schema_text = ""

    for table in schema:
        schema_text += f"\nTable: {table['table']}\n"
        schema_text += table["create_statement"] + "\n"
        schema_text += f"Sample rows: {table['sample_rows']}\n"

    prompt = f"""
You are an expert SQLite query generator.

Your task is to convert the user's question into ONE valid SQLite query.

DATABASE SCHEMA:
{schema_text}

USER QUESTION:
{user_question}

RULES:
1. Generate only a single SQLite SELECT query.
2. You may use WITH (CTEs) followed by SELECT.
3. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or other modifying statements.
4. Use only tables and columns present in the schema.
5. Do not include explanations or Markdown code fences.
6. Return only the SQL query.

SQL QUERY:
"""

    sql = ask_llm(prompt)

    return sql.strip()



def validate_sql(sql):
    """Allow exactly one read-only SELECT or WITH...SELECT query."""

    try:
        # Reject empty input.
        if not sql or not sql.strip():
            return False

        # Parse SQL using SQLite syntax.
        statements = sqlglot.parse(sql, read="sqlite")

        # Allow exactly one SQL statement.
        if len(statements) != 1 or statements[0] is None:
            return False

        query = statements[0]

        # Allow only SELECT queries or WITH...SELECT queries.
        if not isinstance(query, exp.Query):
            return False

        # Reject database modification and administrative commands.
        blocked = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Drop,
            exp.Alter,
            exp.Create,
            exp.Command,
        )

        for node in query.walk():
            if isinstance(node, blocked):
                return False

        # Reject queries that contain SELECT INTO.
        if any(isinstance(node, exp.Into) for node in query.walk()):
            return False

        return True

    except (sqlglot.errors.ParseError, TypeError):
        return False


def execute_sql(sql):
    """Execute a validated SQL query using a read-only connection."""

    if not validate_sql(sql):
        raise ValueError("Unsafe SQL query rejected!")

    # Connect in read-only mode.
    db_uri = f"{DB_PATH.as_uri()}?mode=ro"
    con = sqlite3.connect(db_uri, uri=True)

    try:
        # Limit results to a maximum of 500 rows.
        safe_sql = f"SELECT * FROM ({sql.rstrip(';')}) LIMIT 500"

        # Return query results as a pandas DataFrame.
        df = pd.read_sql_query(safe_sql, con)

        return df

    finally:
        con.close()


def answer_question(user_question):
    """Generate, validate, execute, and retry SQL once if needed."""

    # First attempt
    sql = generate_sql(user_question)

    if not validate_sql(sql):
        raise ValueError("Gemini generated an unsafe SQL query.")

    try:
        df = execute_sql(sql)
        return sql, df

    except Exception as first_error:
        # Ask Gemini to correct the failed query.
        correction_prompt = f"""
You are an expert SQLite query debugger.

The original user question:
{user_question}

The SQL query that failed:
{sql}

SQLite error:
{first_error}

Database schema:
{get_database_schema()}

Correct the SQL query.

Rules:
1. Return exactly one SQLite SELECT query.
2. Use only existing tables and columns.
3. Do not generate destructive SQL.
4. Return only SQL, without explanations or Markdown.
"""

        corrected_sql = ask_llm(correction_prompt).strip()

        # Validate the corrected query before retrying.
        if not validate_sql(corrected_sql):
            raise ValueError("Corrected SQL query is unsafe.")

        # Retry only once.
        corrected_df = execute_sql(corrected_sql)

        return corrected_sql, corrected_df
