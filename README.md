Food Ordering and Management System

A Python-based food ordering and management system with MySQL database integration. Built as a Computer Science project, it lets customers browse a menu, place orders within a set budget, track calorie intake, and modify orders after they're placed.

Features

- **Display Menu** – view all available dishes with price and calorie count per serving
- **Take Order** – enter customer details, set a budget, and place an order across multiple items
- **Budget Management** – automatically warns the user if their order exceeds their set budget, with options to:
  - Continue anyway
  - Cancel the order
  - Modify item quantities
  - Delete specific dishes
- **Modify Order** – add items, remove items, or update quantities even after the order is placed
- **View Orders** – view the current order or the full order history for a customer
- **Calorie Tracking** – total calorie count is calculated and displayed alongside the bill
- **Data Validation** – input checks for names, phone numbers, budgets, and quantities

Tech Stack

- **Language:** Python
- **Database:** MySQL (via `mysql-connector-python`)
- **Libraries:** `datetime`, `tabulate`

Requirements

```
mysql-connector-python
tabulate
```

Install them with:
```bash
pip install mysql-connector-python tabulate
```

You'll also need **MySQL Server** installed and running locally.

Setup & Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/food-ordering-system.git
   cd food-ordering-system
   ```

2. Install the required Python packages (see above).

3. Set up your MySQL connection. Open the source file and update the `connect_to_db()` function with your own credentials:
   ```python
   def connect_to_db():
       return mysql.connector.connect(
           host="localhost",
           user="root",
           password="your_password_here",
           database="BILLMANAGEMENT"
       )
   ```

4. Run the program:
   ```bash
   python main.py
   ```

   On first run, the program automatically creates the required tables (`orders` and `menu`) and populates the menu with default dishes.

## ▶️ How to Use

Once running, you'll see a main menu with 5 options:

```
1. Display Menu
2. Take Order
3. Modify Order
4. View Orders
5. Exit
```

- **Display Menu** – lists all dishes with menu number, price, and calories
- **Take Order** – enter your name, phone number, and budget, then place your order using the format `menu_no:quantity` (e.g., `1:2,3:1` for 2 pizzas and 1 pasta)
- **Modify Order** – add, remove, or update items in the most recent order
- **View Orders** – view your current order or all past orders

Project Structure

```
food-ordering-system/
├── main.py          # Main program (menu, order, budget, DB logic)
├── docs/            # Project report, documentation
└── README.md
```

## 🧩 Database Schema

**menu**
| Column | Type |
|---|---|
| menu_no | INT (Primary Key) |
| dish_name | VARCHAR(100) |
| price | DECIMAL(10,2) |
| calorie_per_serving | INT |

**orders**
| Column | Type |
|---|---|
| order_id | INT (Primary Key) |
| customer_name | VARCHAR(100) |
| phone_no | VARCHAR(15) |
| order_date | DATETIME |
| dishes_ordered | TEXT |
| total_bill | DECIMAL(10,2) |
| total_calorie | INT |

 Testing

The project was tested using multiple methods including boundary value testing, scenario testing, stress testing, error handling testing, data validation testing, and extreme data testing — covering edge cases like invalid budgets, invalid item names, and large order volumes.
