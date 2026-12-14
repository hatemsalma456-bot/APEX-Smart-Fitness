
import pandas as pd

from Database.database import connect_db


def query_df(sql, params=()):
    conn = connect_db()

    try:
        cursor = conn.execute(sql, tuple(params))
        rows = cursor.fetchall()

        if cursor.description is None:
            return pd.DataFrame()

        columns = [
            column.name if hasattr(column, "name") else column[0]
            for column in cursor.description
        ]

        return pd.DataFrame(rows, columns=columns)

    finally:
        conn.close()


def scalar(sql, params=()):
    df = query_df(sql, params)

    if df.empty:
        return 0

    return int(df.iloc[0, 0])
