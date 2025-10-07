import tkinter as tk
from tkinter import messagebox, simpledialog
import mysql.connector
from mysql.connector import Error

# Database connection parameters
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "root"
DB_NAME = "banking"

# Connect to database
def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )

class LoginRegisterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Banking System - Login/Register")
        self.geometry("350x150")
        self.resizable(False, False)
        self.configure(bg="#D0E9F6")

        tk.Label(self, text="Username:", bg="#D0E9F6", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="e")
        self.username_entry = tk.Entry(self)
        self.username_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(self, text="Password:", bg="#D0E9F6", font=("Arial", 10, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.password_entry = tk.Entry(self, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=5)

        self.login_btn = tk.Button(self, text="Login", width=10, bg="#6BB5FF", fg="white", command=self.login)
        self.login_btn.grid(row=2, column=0, padx=10, pady=10)

        self.register_btn = tk.Button(self, text="Register", width=10, bg="#44D388", fg="white", command=self.register)
        self.register_btn.grid(row=2, column=1, padx=10, pady=10)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Input error", "Please enter both username and password")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = "SELECT Balance FROM users WHERE Username=%s AND Password=%s"
            cursor.execute(query, (username, password))
            result = cursor.fetchone()
            if result:
                messagebox.showinfo("Login Success", f"Welcome {username}!")
                self.destroy()
                AccountDashboard(username)
            else:
                messagebox.showerror("Login Failed", "Invalid username or password")
        except Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Input error", "Please enter both username and password")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE Username=%s", (username,))
            if cursor.fetchone():
                messagebox.showerror("Registration Failed", "Username already exists")
            else:
                cursor.execute("INSERT INTO users (Username, Password, Balance) VALUES (%s, %s, %s)", (username, password, 1000.0))
                conn.commit()
                messagebox.showinfo("Registration Success", "You have successfully registered!")
        except Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

class AccountDashboard(tk.Tk):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.title(f"Account Dashboard - {username}")
        self.geometry("400x350")
        self.resizable(False, False)
        self.configure(bg="#D9F6D0")

        self.balance_label = tk.Label(self, text="Balance: Loading...", font=("Arial", 14), bg="#D9F6D0")
        self.balance_label.pack(pady=10)

        self.refresh_btn = tk.Button(self, text="Refresh Balance", width=20, bg="#FFA500", fg="white", command=self.update_balance)
        self.refresh_btn.pack(pady=5)

        self.deposit_btn = tk.Button(self, text="Deposit Money", width=20, bg="#228B22", fg="white", command=self.deposit_money)
        self.deposit_btn.pack(pady=5)

        self.transfer_btn = tk.Button(self, text="Fund Transfer", width=20, bg="#6A5ACD", fg="white", command=self.transfer_funds)
        self.transfer_btn.pack(pady=5)

        self.history_btn = tk.Button(self, text="Transaction History", width=20, bg="#DC143C", fg="white", command=self.view_history)
        self.history_btn.pack(pady=5)

        self.update_balance()
        self.mainloop()

    def update_balance(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT Balance FROM users WHERE Username=%s", (self.username,))
            result = cursor.fetchone()
            if result:
                balance = result[0]
                self.balance_label.config(text=f"Balance: ₹ {balance:,.2f}")
            else:
                self.balance_label.config(text="Balance: N/A")
        except Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def deposit_money(self):
        amount_str = simpledialog.askstring("Deposit Funds", "Enter amount to deposit:")
        if not amount_str:
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Invalid Amount", "Amount must be positive")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid number")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            conn.start_transaction()

            cursor.execute("SELECT UserID FROM users WHERE Username=%s", (self.username,))
            user = cursor.fetchone()
            if not user:
                messagebox.showerror("Error", "User not found")
                return
            user_id = user[0]

            cursor.execute("UPDATE users SET Balance = Balance + %s WHERE Username=%s", (amount, self.username))
            cursor.execute("INSERT INTO transactions (UserID, Type, Amount) VALUES (%s, 'Deposit', %s)", (user_id, amount))

            conn.commit()
            messagebox.showinfo("Success", f"₹ {amount:,.2f} deposited successfully!")
            self.update_balance()
        except Error as e:
            conn.rollback()
            messagebox.showerror("Deposit Failed", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def transfer_funds(self):
        recipient = simpledialog.askstring("Transfer Funds", "Enter recipient username:")
        if not recipient:
            return
        amount_str = simpledialog.askstring("Transfer Funds", "Enter amount to transfer:")
        if not amount_str:
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Invalid Amount", "Amount must be positive")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid number")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            conn.start_transaction()

            cursor.execute("SELECT Balance, UserID FROM users WHERE Username=%s", (self.username,))
            sender = cursor.fetchone()
            if not sender:
                messagebox.showerror("Error", "Sender not found")
                return
            sender_balance, sender_id = sender
            if sender_balance < amount:
                messagebox.showerror("Insufficient Funds", "You do not have enough balance")
                return

            cursor.execute("SELECT UserID FROM users WHERE Username=%s", (recipient,))
            recipient_data = cursor.fetchone()
            if not recipient_data:
                messagebox.showerror("Error", "Recipient not found")
                return
            recipient_id = recipient_data[0]

            cursor.execute("UPDATE users SET Balance = Balance - %s WHERE Username=%s", (amount, self.username))
            cursor.execute("UPDATE users SET Balance = Balance + %s WHERE Username=%s", (amount, recipient))
            cursor.execute("INSERT INTO transactions (UserID, Type, Amount) VALUES (%s, 'Transfer', %s)", (sender_id, amount))

            conn.commit()
            messagebox.showinfo("Success", "Transfer completed successfully!")
            self.update_balance()
        except Error as e:
            conn.rollback()
            messagebox.showerror("Transaction Failed", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def view_history(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT Type, Amount, Timestamp 
                FROM transactions 
                WHERE UserID = (SELECT UserID FROM users WHERE Username=%s) 
                ORDER BY Timestamp DESC
            """, (self.username,))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Transaction History", "No transactions found.")
                return

            history_text = "Transaction History:\n\n"
            for t_type, amount, timestamp in rows:
                history_text += f"{t_type} - ₹ {amount:,.2f} on {timestamp}\n"

            messagebox.showinfo("Transaction History", history_text)
        except Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

if __name__ == "__main__":
    app = LoginRegisterApp()
    app.mainloop()
