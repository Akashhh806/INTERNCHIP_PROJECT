import mysql.connector

def connect():
    # Opens a connection to your local MySQL server
    # Returns a database_connection object other files use to run SQL queries
    database_connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Akash@2006",
        database="finance"
    )
    return database_connection