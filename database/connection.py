
import mysql.connector
from mysql.connector import Error

from config import Config


def get_connection():

    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            port=Config.DB_PORT
        )

        if connection.is_connected():
            return connection

    except Error as e:
        raise RuntimeError(
            f"MySQL connection failed: {e}"
        ) from e
