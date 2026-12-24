import pymysql
import os
from dotenv import load_dotenv
load_dotenv()

def get_connection():

    connection = pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password=os.environ["MYSQL_PASSWORD"],
        database="resume_analyzer",
        cursorclass=pymysql.cursors.DictCursor
    )

    return connection


if __name__ == "__main__":

    connection = get_connection()

    print("Database Connected Successfully")

    connection.close()