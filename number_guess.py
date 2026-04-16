import math
import random
import mysql.connector
from mysql.connector import Error

# --- DATABASE SETUP ---
def init_db():
    try:
        # Update these credentials with your actual MySQL info
        conn = mysql.connector.connect(
            host='localhost',
            user='root',         # Default is often 'root'
            password='muthu1517', # Replace with your MySQL password
            database='game_db'    # Ensure this database exists
        )
        
        if conn.is_connected():
            cursor = conn.cursor()
            # Create the table if it doesn't exist
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scoreboard (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    player_name VARCHAR(255),
                    range_played VARCHAR(50),
                    tries INT,
                    result VARCHAR(10),
                    game_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def save_score(conn, name, lower, upper, tries, result):
    try:
        cursor = conn.cursor()
        range_str = f"{lower}-{upper}"
        query = "INSERT INTO scoreboard (player_name, range_played, tries, result) VALUES (%s, %s, %s, %s)"
        values = (name, range_str, tries, result)
        
        cursor.execute(query, values)
        conn.commit()  # Required to save changes in MySQL
    except Error as e:
        print(f"Failed to save score: {e}")

def show_leaderboard(conn):
    try:
        cursor = conn.cursor()
        query = "SELECT player_name, tries, range_played FROM scoreboard WHERE result = 'Win' ORDER BY tries ASC LIMIT 5"
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if rows:
            print("\n--- GLOBAL LEADERBOARD (Top 5) ---")
            for idx, (p_name, p_tries, p_range) in enumerate(rows, 1):
                print(f"{idx}. {p_name} | {p_tries} tries | Range: {p_range}")
    except Error as e:
        print(f"Error fetching leaderboard: {e}")

# --- GAME LOGIC ---
def play_game(conn, player_name):
    try:
        lower = int(input("\nEnter Lower bound: "))
        upper = int(input("Enter Upper bound: "))
        
        if lower >= upper:
            print("Invalid range! Upper must be greater than lower.")
            return

        secret = random.randint(lower, upper)
        chances = math.ceil(math.log2(upper - lower + 1))
        print(f"You have {chances} chances!")

        for count in range(1, chances + 1):
            guess = int(input(f"Guess {count}/{chances}: "))
            
            if guess == secret:
                print(f"Congrats! You won in {count} tries.")
                save_score(conn, player_name, lower, upper, count, "Win")
                return
            print("Too low!" if guess < secret else "Too high!")

        print(f"Out of turns! The number was {secret}.")
        save_score(conn, player_name, lower, upper, chances, "Loss")
        
    except ValueError:
        print("Please enter valid integers.")

if __name__ == "__main__":
    connection = init_db()
    if connection:
        name = input("Enter your name: ")
        while True:
            play_game(connection, name)
            show_leaderboard(connection)
            if input("\nPlay again? (y/n): ").lower() != 'y':
                break
        connection.close()
