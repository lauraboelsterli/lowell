import sqlite3
import pandas as pd

def display_table(db_path, table_name):
    conn = sqlite3.connect(db_path)
    query = f"SELECT * FROM {table_name}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def find_terms_in_multiple_documents(db_path, min_docs=2):
    conn = sqlite3.connect(db_path)
    query = """
        SELECT t.term, COUNT(dt.document_id) AS document_count
        FROM Terms t
        JOIN DocumentTerms dt ON t.term_id = dt.term_id
        GROUP BY t.term_id, t.term
        HAVING document_count >= ?;
    """
    df = pd.read_sql_query(query, conn, params=(min_docs,))
    conn.close()
    return df


def fetch_documents_by_term(db_path, term):
    # fix this its fetching dupes 
    conn = sqlite3.connect(db_path)
    query = """
    SELECT d.document_id, d.page_num, d.catalog_id, d.title, d.author, d.date, d.summary
    FROM Documents d
    JOIN DocumentTerms dt ON d.document_id = dt.document_id
    JOIN Terms t ON dt.term_id = t.term_id
    WHERE t.term = ?
    """
    df = pd.read_sql_query(query, conn, params=(term,))
    conn.close()
    return df

# Function to fetch all terms
def fetch_all_terms(db_path):
    conn = sqlite3.connect(db_path)
    query = """
    SELECT term FROM Terms 
    ORDER BY term ASC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df['term'].tolist()

def fetch_documents_by_partial_term(db_path, term):
    conn = sqlite3.connect(db_path)
    query = """
    SELECT d.page_num, d.catalog_id, d.title, d.author, d.date, d.summary
    FROM Documents d
    JOIN DocumentTerms dt ON d.document_id = dt.document_id
    JOIN Terms t ON dt.term_id = t.term_id
    WHERE t.term LIKE ? OR d.author LIKE ? OR d.title LIKE ? OR d.summary LIKE ?
    """
    # Add wildcards around the search term for partial matching
    # df = pd.read_sql_query(query, conn, params=(f"%{term}%",))
    search_param = f"%{term}%"
    df = pd.read_sql_query(query, conn, params=(search_param, search_param, search_param, search_param))
    conn.close()
    return df


def fetch_types(db_path):
    # i could use this query to classifiy which passages i will do full text extraction with 
    # or just make visualization for everything bt glass plate envelopes and glass plates 
    conn = sqlite3.connect(db_path)
    query = "SELECT format FROM Catalogs"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df['format'].tolist()


# def main():
#     db_path = "starchive.db"
#     tables = ["Documents", "Catalogs", "Terms", "DocumentTerms"]

#     # for table in tables:
#         # print(f"Table: {table}")
#         # df = display_table(db_path, table)
#         # print(df)
#         # print("\n")

#     # terms_in_multiple_docs = find_terms_in_multiple_documents(db_path, min_docs=2)
#     # print(terms_in_multiple_docs)

#     print(fetch_types(db_path))

#     # process the ten catalogs  after i set everything up in ood 

# if __name__ == "__main__":
#     main()
