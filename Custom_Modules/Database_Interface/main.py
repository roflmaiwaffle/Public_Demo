# main.py
from db import execute_query, execute_non_query, call_function
import hierarchical_config  # noqa: F401

def main():
    # 1. Running a custom SELECT query with parameters (safe from SQL injection)
    print("Fetching active users...")
    query = "SELECT user_id, username, email FROM users WHERE status = %s AND signup_date >= %s;"
    users = execute_query(query, params=('active', '2026-01-01'))

    for user in users:
        # Because of RealDictCursor, keys match your column names directly
        print(f"User: {user['username']} ({user['email']})")

    # 2. Running an UPDATE / INSERT statement
    print("\nUpdating user login timestamp...")
    update_query = "UPDATE users SET last_login = NOW() WHERE user_id = %s;"
    execute_non_query(update_query, params=(42,))

    # 3. Calling a PostgreSQL stored function/procedure
    print("\nExecuting database function...")
    # Assuming you have a PostgreSQL function named 'calculate_monthly_metrics'
    results = call_function('calculate_monthly_metrics', params=(10, 2026))
    for row in results:
        print(row)


if __name__ == "__main__":
    main()