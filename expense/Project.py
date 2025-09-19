import os
import json
import matplotlib.pyplot as plt
from datetime import datetime
import mysql.connector


class Expense:
    def __init__(self, amount, category, date, description=""):
        self.amount = amount
        self.category = category
        self.date = datetime.strptime(date, '%Y-%m-%d')
        self.description = description
        
        self.mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="expense"
        )
        self.mycursor = self.mydb.cursor()

    def __str__(self):
        return f"{self.date.date()} - {self.category} - ${self.amount:.2f} ({self.description})"

    def to_dict(self):
        return {
            'amount': self.amount,
            'category': self.category,
            'date': self.date.strftime('%Y-%m-%d'),
            'description': self.description
        }

    @staticmethod
    def from_dict(data):
        return Expense(data['amount'], data['category'], data['date'], data['description'])

class ExpenseManager:
    def __init__(self):
        self.expenses = []
        
    def add_expense(self, amount, category, date, description=""):
        filename="expense.json"
        expense = Expense(amount, category, date, description)
        self.expenses.append(expense)
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, filename)
        
        with open(file_path, 'w') as file:
            json.dump([e.to_dict() for e in self.expenses], file, indent=4)
        
        sql = "INSERT INTO expense_traker (amount, category, date, description) VALUES (%s, %s, %s, %s)"
        val = (amount, category, date, description)
        expense.mycursor.execute(sql, val)
        expense.mydb.commit()
        

    def remove_expense(self, index, filename="expense.json"):
        if 0 <= index < len(self.expenses):
            expense_to_delete = self.expenses[index]  # Get expense object

            # Delete from MySQL database
            sql = "DELETE FROM expense_traker WHERE amount = %s AND category = %s AND date = %s AND description = %s LIMIT 1"
            val = (expense_to_delete.amount, expense_to_delete.category, expense_to_delete.date.strftime('%Y-%m-%d'), expense_to_delete.description)
            expense_to_delete.mycursor.execute(sql, val)
            expense_to_delete.mydb.commit()

            # Remove from the list and save to JSON
            del self.expenses[index]
            self.save_to_file(filename)
            print("Expense removed successfully.")
        else:
            print("Invalid index")

    def view_expenses(self):
        for i, expense in enumerate(self.expenses):
            print(f"{i}. {expense}")

    def filter_expenses(self, category=None, start_date=None, end_date=None):
        filtered = self.expenses

        if category:
            filtered = [e for e in filtered if e.category == category]

        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
            filtered = [e for e in filtered if e.date >= start_date]

        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
            filtered = [e for e in filtered if e.date <= end_date]

        for i, expense in enumerate(filtered):
            print(f"{i}. {expense}")

    def save_to_file(self, filename="expense.json"):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, filename)
        
        with open(file_path, 'w') as file:
            json.dump([e.to_dict() for e in self.expenses], file, indent=4)

    def load_from_file(self, filename):
        try:
            with open(filename, 'r') as file:
                data = json.load(file)
                self.expenses = [Expense.from_dict(e) for e in data]
        except:
            print("No existing data file found.")

    def get_weekly_expenses(self):
        weekly_data = {}
        for expense in self.expenses:
            weekday = expense.date.strftime('%A')
            weekly_data[weekday] = weekly_data.get(weekday, 0) + expense.amount
        return weekly_data

    def plot_weekly_expenses(self):
        weekly_data = self.get_weekly_expenses()
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        expenses = [weekly_data.get(day, 0) for day in days]
        
        plt.figure(figsize=(10, 5))
        plt.bar(days, expenses, color='skyblue')
        plt.title('Weekly Expenses')
        plt.xlabel('Day of the Week')
        plt.ylabel('Total Expense ($)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def plot_category_expenses(self):
        category_totals = {}
        for expense in self.expenses:
            category_totals[expense.category] = category_totals.get(expense.category, 0) + expense.amount
        sorted_categories = dict(sorted(category_totals.items(), key=lambda x: x[1], reverse=True))
        plt.figure(figsize=(12, 6))
        bars = plt.bar(sorted_categories.keys(), sorted_categories.values())
        plt.title('Total Expenses by Category')
        plt.xlabel('Category')
        plt.ylabel('Total Amount ($)')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()


# Main Program
def main():
    manager = ExpenseManager()
    manager.load_from_file('expense.json')

    while True:
        print("\nExpense Tracker Menu")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Remove Expense")
        print("4. Show Weekly Expenses")
        print("5. Show Category Expenses")
        print("6. Filtered output")
        print("7. Save and Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            amount = float(input("Enter amount: "))
            category = input("Enter category: ")
            date = input("Enter date (YYYY-MM-DD): ")
            description = input("Enter description (optional): ")
            manager.add_expense(amount, category, date, description)
        elif choice == '2':
            manager.view_expenses()
        elif choice == '3':
            manager.view_expenses()
            index = int(input("Enter the index of the expense to remove: "))
            manager.remove_expense(index)
        elif choice == '4':
            manager.plot_weekly_expenses()
        elif choice == '5':
            manager.plot_category_expenses()  
        elif choice == '6':
            if int(input("Press 1 to enter category else press 0: ")):
                Category = input("Enter the category:") 
                print(manager.filter_expenses(Category,None,None))
            if int(input("Press 1 to enter start date else press 0: ")):
                startDate = input("Enter the start Date:")
                print(manager.filter_expenses(None,startDate,None))
            if int(input("Press 1 to enter end date else press 0: ")):
                EndDate = input("Enter the End Date: ")       
                print(manager.filter_expenses(None,None,EndDate)) 

        elif choice == '7':
            manager.save_to_file('expense.json')
            print("Expenses saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
