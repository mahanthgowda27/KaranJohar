# db.py
# Database utility functions for epic_recipe_optimization
# Shared database connection and query execution utilities

import mysql.connector
from mysql.connector import pooling

# Database connection pool
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "recipe_app"
}

connection_pool = None

def init_db_pool():
    """Initialize database connection pool"""
    global connection_pool
    if connection_pool is None:
        connection_pool = pooling.MySQLConnectionPool(
            pool_name="mypool",
            pool_size=5,
            **db_config
        )
    return connection_pool

def get_connection():
    """Get a connection from the pool"""
    if connection_pool is None:
        init_db_pool()
    return connection_pool.get_connection()

def fetch_all(query, params=None):
    """Execute query and fetch all results"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        result = cursor.fetchall()
        return result
    finally:
        cursor.close()
        conn.close()

def fetch_one(query, params=None):
    """Execute query and fetch one result"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        result = cursor.fetchone()
        return result
    finally:
        cursor.close()
        conn.close()

def execute(query, params=None):
    """Execute a query (INSERT, UPDATE, DELETE)"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        conn.commit()
        return cursor.rowcount
    finally:
        cursor.close()
        conn.close()

def execute_return_id(query, params=None):
    """Execute query and return the last inserted ID"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()
