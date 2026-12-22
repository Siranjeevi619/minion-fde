import psycopg
from dotenv import load_dotenv

from config import env_loader

load_dotenv()


def get_connection():
    return psycopg.connect(env_loader.database_url)


def insert_ticket(
    customer_id: str, subject: str, description: str, priority: str = "medium"
):
    query = """
        INSERT INTO support_tickets
        (customer_id, subject, description, priority)
        VALUES (%s, %s, %s, %s)
        RETURNING ticket_id;
    """

    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(
            query, (int(customer_id), subject, description, priority)
        )

        ticket_id = cursor.fetchone()[0]

    return {"success": True, "ticket_id": ticket_id, "status": "open"}
