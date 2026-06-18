import mysql.connector
from os import getenv
from dotenv import load_dotenv

load_dotenv()

user = getenv("user")
password = getenv("passwordd")
db_name = getenv("db_name")

mydb = mysql.connector.connect(
    host="localhost",
    user=user,
    password=password,
    database=db_name
)

def insert_new_user(telegram_id, username, first_name):
    mycursor = mydb.cursor()
    sql = """
    INSERT INTO users (telegram_id, username, first_name) VALUES (%s, %s, %s)
    """
    val = (telegram_id, username, first_name)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()

def find_user(user_id):
    mycursor = mydb.cursor()
    sql = """
    SELECT telegram_id FROM users WHERE telegram_id = %s
    """
    val = (user_id,)
    mycursor.execute(sql, val)
    result = mycursor.fetchone()
    mycursor.close()
    return result[0] if result else None

def check_number_of_generation(telegram_id):
    mycursor = mydb.cursor()
    sql = """
    SELECT users WHERE telegram_id = %s
    
    """
    val = (telegram_id, amount)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()



# ================================
# 🔍 Check if Payment was Processed
# ================================
def is_payment_processed(payment_id):
    """Check if a payment ID has already been processed."""
    mycursor = mydb.cursor()
    sql = "SELECT 1 FROM processed_payments WHERE payment_id = %s"
    val = (payment_id,)
    mycursor.execute(sql, val)
    result = mycursor.fetchone()
    mycursor.close()
    return result is not None  # ✅ Returns True if payment exists

# ================================
# ✅ Insert Processed Payment
# ================================
def insert_processed_payment(payment_id, user_id, amount):
    """Insert a processed payment to prevent duplicate processing."""
    mycursor = mydb.cursor()
    sql = "INSERT INTO processed_payments (payment_id, user_id, amount) VALUES (%s, %s, %s)"
    val = (payment_id, user_id, amount)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()

# ================================
# 🔄 Insert Pending Payment
# ================================
def insert_pending_payment(invoice_id, user_id, amount):
    """Insert a new pending payment for tracking."""
    mycursor = mydb.cursor()
    sql = "INSERT INTO pending_payments (invoice_id, user_id, amount) VALUES (%s, %s, %s)"
    val = (invoice_id, user_id, amount)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()

# ================================
# 🔍 Fetch a Single Record
# ================================
def fetch_one(query, params=None):
    """Fetch one record from the database."""
    mycursor = mydb.cursor()
    mycursor.execute(query, params)
    result = mycursor.fetchone()
    mycursor.close()
    return result

# ================================
# delete_pending_payment
# ================================
def delete_pending_payment(payment_id):
    """Delete a pending payment record."""
    mycursor = mydb.cursor()
    sql = "DELETE FROM pending_payments WHERE payment_id = %s"
    val = (payment_id)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()

# ================================
# ➕ Add Generations Securely
# ================================
def add_generation(tg_id, amount, payment_id=None):
    """
    Adds generation credits to a user, but only if the payment was not already processed.
    If payment_id is provided, it ensures that duplicates are not added.
    """
    if payment_id and is_payment_processed(payment_id):
        print(f"⚠ Payment {payment_id} already processed. Skipping duplicate addition.")
        return

    mycursor = mydb.cursor()
    sql = """
    UPDATE users
    SET generation_number = generation_number + %s
    WHERE telegram_id = %s
    """
    val = (amount, tg_id)
    mycursor.execute(sql, val)
    mydb.commit()
    mycursor.close()

    # ✅ Mark the payment as processed (if applicable)
    if payment_id:
        insert_processed_payment(payment_id, tg_id, amount)
