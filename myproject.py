import mysql.connector
from datetime import datetime
from tabulate import tabulate

# Establish MySQL connection
def connect_to_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="pw",  
            database="BILLMANAGEMENT"  
        )
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        exit(1)

# Create tables
def create_tables():
    try:
        db = connect_to_db()
        cursor = db.cursor()

        #Create orders table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INT PRIMARY KEY AUTO_INCREMENT,
            customer_name VARCHAR(100),
            phone_no VARCHAR(15),
            order_date DATETIME,
            dishes_ordered TEXT,
            total_bill DECIMAL(10, 2),
            total_calorie INT
        )
        """)

        # Create menu table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            menu_no INT PRIMARY KEY AUTO_INCREMENT,
            dish_name VARCHAR(100),
            price DECIMAL(10, 2),
            calorie_per_serving INT
        )
        """)

        # Predefined menu items
        menu_data = [
            (1, "Pizza", 200, 285),
            (2, "Burger", 75, 500),
            (3, "Pasta", 150, 350),
            (4, "Noodles", 100, 200),
            (5, "Momos", 50, 200),
            (6, "FrenchFries", 80, 365),
            (7, "Nachos", 150, 300),
            (8, "Donut", 100, 250),
            (9, "Cake", 100, 135),
            (10, "Icecream", 50, 240),
            (11, "Milkshake", 50, 350),
            (12, "Colddrinks", 30, 150)
        ]

        cursor.executemany("""
        INSERT INTO menu (menu_no, dish_name, price, calorie_per_serving)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        dish_name = VALUES(dish_name),
        price = VALUES(price),
        calorie_per_serving = VALUES(calorie_per_serving)
        """, menu_data)

        db.commit()
        print("Tables created and menu populated successfully.")
    except mysql.connector.Error as err:
        print(f"Error creating tables or populating menu: {err}")
    finally:
        db.close()

#Budget Management
def budget(customer_budget, total_bill, total_calorie, customer_name, phone_no, order_date, dishes_ordered_str):
    db = connect_to_db()
    cursor = db.cursor()

    while total_bill > customer_budget:
        print("Total bill exceeds your budget amount entered!!")
        question = input("Do you want to continue? (Yes/No/Modify quantities/Delete dishes): ").lower()

    # Get the last order's ID
        cursor.execute("SELECT MAX(order_id) FROM orders")
        last_order_id = cursor.fetchone()[0]

        if not last_order_id:
            print("No orders found to modify.")
            return

        cursor.execute("SELECT * FROM orders WHERE order_id = %s", (last_order_id,))
        order = cursor.fetchone()

        if not order:
            print("Order not found.")
            return

        dishes_ordered_str = order[4]
        total_bill = float(order[5])
        total_calorie = int(order[6])

        if question == "yes":
            headers = ["Customer Name", "Phone Number", "Date of Order", "Dishes Ordered", "Total Bill", "Total Calories"]
            data = [[customer_name, phone_no, order_date, dishes_ordered_str, total_bill, total_calorie]]
            print("\nOrder placed successfully!")
            print(tabulate(data, headers=headers, tablefmt="grid"))
            break  # Exit the loop and finalize the order
    
        elif question == "no":
            print("Order not placed.")
            cursor.execute("DELETE FROM orders WHERE customer_name = %s AND order_date= %s AND phone_no = %s AND order_id = %s",
                           (customer_name, order_date, phone_no, last_order_id))
            db.commit()
            break  # Exit the loop, cancel the order
    
        elif question == "modify quantities":  # Modify the quantities of existing items in the order
            current_items = order[4].split(", ")
            print("Current Items and Quantities:")
            for idx, item in enumerate(current_items):
                print(f"{idx + 1}. {item}")
        
            try:
                update_idx = int(input("Enter the item number to update quantity: ")) - 1
                if 0 <= update_idx < len(current_items):
                    dish_info = current_items[update_idx].split(":")
                    if len(dish_info) != 2 or not dish_info[1].isdigit():
                        print("Error: Invalid format or quantity is not a valid number.")
                        return
                    
                    dish_name = dish_info[0]
                    original_quantity = int(dish_info[1])
                
                    updated_quantity = int(input(f"Enter the new quantity for {dish_name}: "))

                    cursor.execute("SELECT price, calorie_per_serving FROM menu WHERE dish_name = %s", (dish_name,))
                    dish = cursor.fetchone()

                    if dish:
                        
                # Original price and calorie per serving for the dish
                        original_bill = float(dish[0])
                        original_calorie = int(dish[1])

                # Calculate the new bill and calorie count with the updated quantity
                        new_bill = original_bill * updated_quantity
                        new_calorie = original_calorie * updated_quantity

                # Updated total bill and total calorie count (subtracting the old values and adding the new ones)
                        updated_total_bill = float(order[5]) - (original_bill * original_quantity) + new_bill
                        updated_total_calorie = int(order[6]) - (original_calorie * original_quantity) + new_calorie

                        current_items[update_idx] = f"{dish_name}:{updated_quantity}"
                        updated_dishes = ", ".join(current_items)

                        cursor.execute("UPDATE orders SET dishes_ordered = %s, total_bill = %s, total_calorie = %s WHERE order_id = %s",
                               (updated_dishes, updated_total_bill, updated_total_calorie, last_order_id))
                        db.commit()

                        total_bill = updated_total_bill
                        total_calorie = updated_total_calorie

                        print("Quantity updated successfully!")
                        headers = ["Customer Name", "Phone Number", "Date of Order", "Dishes Ordered", "Total Bill", "Total Calories"]
                        data = [[customer_name, phone_no, order_date, updated_dishes, updated_total_bill, updated_total_calorie]]
                        print(tabulate(data, headers=headers, tablefmt="grid"))
                    else:
                        print("Error: Dish details not found in menu.")
                else:
                    print("Invalid item number.")

            except ValueError:
                print("Error: Invalid input. Please enter a valid number.")
    
        elif question == "delete dishes": # Delete an item from the current order
            current_items = order[4].split(", ")
            print("Current Items:")
            for idx, item in enumerate(current_items):
                print(f"{idx + 1}. {item}")
        
            remove_idx = int(input("Enter the item number to remove: ")) - 1
            if 0 <= remove_idx < len(current_items):
                removed_item = current_items.pop(remove_idx)
                print(f"Removed: {removed_item}")
                dish_name = removed_item.split(":")[0]

                cursor.execute("SELECT price, calorie_per_serving FROM menu WHERE dish_name = %s", (dish_name,))
                dish = cursor.fetchone()

                if dish:
                # Original price and calorie per serving for the dish
                    original_bill = float(dish[0])
                    original_calorie = int(dish[1])

                # Original quantity of this dish in the order (before the update)
                    original_quantity = int(removed_item.split(":")[1])

                # Calculate the new bill and calorie count after the item removal
                    updated_total_bill = float(order[5]) - (original_bill * original_quantity)
                    updated_total_calorie = int(order[6]) - (original_calorie * original_quantity)

                    updated_dishes = ", ".join(current_items)

                    cursor.execute("UPDATE orders SET dishes_ordered = %s, total_bill = %s, total_calorie = %s WHERE order_id = %s",
                               (updated_dishes, updated_total_bill, updated_total_calorie, last_order_id))
                    db.commit()

                    total_bill = updated_total_bill
                    total_calorie = updated_total_calorie

                    print("Item removed successfully!")
                    headers = ["Customer Name", "Phone Number", "Date of Order", "Dishes Ordered", "Total Bill", "Total Calories"]
                    data = [[customer_name, phone_no, order_date, updated_dishes, updated_total_bill, updated_total_calorie]]
                    print(tabulate(data, headers=headers, tablefmt="grid"))
                else:
                    print("Error: Dish details not found in menu.")
            else:
                print("Invalid item number.")
    
        else:
            print("Invalid choice. Please enter 'Yes', 'No', 'Modify quantities', or 'Delete dishes'.")
            print("Order not placed.")
            cursor.execute("DELETE FROM orders WHERE customer_name = %s AND order_date = %s AND phone_no = %s AND order_id = %s", (customer_name, order_date, phone_no, last_order_id))
            db.commit()
            break  # Exit the loop and cancel the order

    else:
        headers = ["Customer Name", "Phone Number", "Date of Order", "Dishes Ordered", "Total Bill", "Total Calories"]
        data = [[customer_name, phone_no, order_date, dishes_ordered_str, total_bill, total_calorie]]
        print()
        print("\nOrder placed successfully!")
        print(tabulate(data, headers=headers, tablefmt="grid"))

    db.commit()
    db.close()

#To Display the Menu
def display_menu():
    try:
        db = connect_to_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM menu")
        menu = cursor.fetchall()

        if not menu:
            print("Menu is empty.")
            return

        print("\n--- Menu ---")
        headers = ["Menu No.", "Dish Name", "Price", "Calories/Serving"]
        print(tabulate(menu, headers=headers, tablefmt="grid"))
    except mysql.connector.Error as err:
        print(f"Error fetching menu: {err}")
    finally:
        db.close()

#To take order
def take_order():
    try:
        db = connect_to_db()
        cursor = db.cursor()

        # Get customer details
        customer_name = input("Enter customer name: ").strip()
        while not customer_name.isalpha():
            print("Invalid input. Please enter a valid name containing only alphabets.")
            customer_name = input("Enter customer name: ").strip()

        phone_no = input("Enter phone number: ").strip()
        while not phone_no.isdigit() or len(phone_no) != 10:
            print("Invalid phone number. Please enter a valid 10-digit phone number.")
            phone_no = input("Enter phone number: ").strip()

        # Get customer budget with validation
        while True:
            try:
                global customer_budget 
                customer_budget = float(input("Enter your budget: ").strip())
                if customer_budget <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Invalid input. Please enter a positive numeric value for the budget.")

        order_date = datetime.now().strftime('%Y-%m-%d')

        
        display_menu()
        print("\nEnter menu numbers and quantities in the format menu_no:quantity (e.g., 1:2,2:3)")
        order_input = input("Enter your order: ").strip()

        if not order_input:
            print("No order input provided.")
            return

        dishes = []
        quantities = []

        for item in order_input.split(","):
            try:
                menu_no, quantity = map(int, item.split(":"))
                if quantity <= 0:
                    raise ValueError("Quantity must be positive.")

                cursor.execute("SELECT dish_name, price, calorie_per_serving FROM menu WHERE menu_no = %s", (menu_no,))
                dish = cursor.fetchone()

                if dish:
                    dishes.append(dish)
                    quantities.append(quantity)
                else:
                    print(f"Menu number {menu_no} not found. Skipping.")
            except ValueError as ve:
                print(f"Invalid format or value in order input '{item}': {ve}. Skipping.")
        total_bill = sum(float(dish[1]) * quantities[i] for i, dish in enumerate(dishes))
        total_calorie = sum(dish[2] * quantities[i] for i, dish in enumerate(dishes))

        # Calculate total bill and calorie count
        if dishes:
            dishes_ordered = ", ".join([f"{dish[0]}:{quantity}" for dish, quantity in zip(dishes, quantities)])
            quantities_str = ", ".join([str(quantity) for quantity in quantities]) #can also use quantities_str = ", ".join(map(str, quantities))
            dishes_ordered_str = str(dishes_ordered)

            cursor.execute("INSERT INTO orders (customer_name, phone_no, order_date, dishes_ordered, total_bill, total_calorie) VALUES (%s, %s, %s, %s, %s, %s)",
                   (customer_name, phone_no, order_date, dishes_ordered_str, total_bill, total_calorie))

            db.commit()

            budget(customer_budget, total_bill, total_calorie, customer_name, phone_no, order_date, dishes_ordered)
        else:
            print("No valid dishes were ordered.")
    except mysql.connector.Error as err:
        print(f"Error processing order: {err}")
    finally:
        db.close()

#To modify order once placed
def modify_order():
    db = connect_to_db()
    cursor = db.cursor()

    try:
        # Automatically fetch the last order_id
        cursor.execute("SELECT MAX(order_id) FROM orders")
        last_order_id = cursor.fetchone()[0]

        if not last_order_id:
            print("No orders found to modify.")
            return

        cursor.execute("SELECT customer_name, phone_no, order_date FROM orders WHERE order_id = %s", (last_order_id,))
        details = cursor.fetchone()
        customer_name = details[0]
        phone_no = details[1]
        order_date = details[2]

        cursor.execute("SELECT * FROM orders WHERE order_id = %s", (last_order_id,))
        order = cursor.fetchone()
        
        if not order:
            print("Order not found.")
            return

        print(f"Current Order: {dishes_ordered_str}")
        print("1. Add Items\n2. Remove Items\n3. Update Quantities")
        
        try:
            choice = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid input. Please enter a valid number (1, 2, or 3).")
            return

        if choice == 1:
            # Adding Items
            display_menu()
            try:
                new_items = input("Enter menu numbers and quantities to add (menu_no:quantity, menu_no:quantity): ")
                dishes = []
                quantities = []

                for i in new_items.split(","):
                    menu_no, quantity = map(int, i.split(":"))
                    cursor.execute("SELECT dish_name, price, calorie_per_serving FROM menu WHERE menu_no = %s", (menu_no,))
                    dish = cursor.fetchone()
                    if dish:
                        dishes.append(dish)
                        quantities.append(quantity)
                    else:
                        print(f"Menu item {menu_no} not found. Skipping...")

                if not dishes:
                    print("No valid menu items to add. Aborting operation.")
                    return

                total_bill_add = sum(float(dish[1]) * quantities[i] for i, dish in enumerate(dishes))
                total_calorie_add = sum(dish[2] * quantities[i] for i, dish in enumerate(dishes))
                updated_dishes = order[4] + ", " + ", ".join([f"{dish[0]}:{quantity}" for dish, quantity in zip(dishes, quantities)])
                updated_total_bill = float(order[5]) + total_bill_add
                updated_total_calorie = int(order[6]) + total_calorie_add

                cursor.execute(
                    "UPDATE orders SET dishes_ordered = %s, total_bill = %s, total_calorie = %s WHERE order_id = %s",
                    (updated_dishes, updated_total_bill, updated_total_calorie, last_order_id),
                )
                db.commit()
                print("Items added successfully!")
            except ValueError:
                print("Invalid input format. Please enter menu items as menu_no:quantity pairs.")
            except Exception as e:
                print(f"An error occurred while adding items: {e}")

        elif choice == 2:
            # Removing Items
            current_items = order[4].split(", ")
            print("Current Items:")
            for idx, item in enumerate(current_items):
                print(f"{idx + 1}. {item}")

            try:
                remove_idx = int(input("Enter the item number to remove: ")) - 1
                if 0 <= remove_idx < len(current_items):
                    removed_item = current_items.pop(remove_idx)
                    print(f"Removed: {removed_item}")

                    item_info = removed_item.split(":")
                    dish_name = item_info[0]
                    original_quantity = int(item_info[1]) if len(item_info) > 1 else 1

                    cursor.execute("SELECT price, calorie_per_serving FROM menu WHERE dish_name = %s", (dish_name,))
                    dish = cursor.fetchone()

                    if dish:
                        original_bill = float(dish[0])  # Price of the dish
                        original_calorie = int(dish[1])  # Calorie count for the dish

                        # Calculate the new total bill and total calorie count after the item removal
                        updated_total_bill = float(order[5]) - (original_bill * original_quantity)
                        updated_total_calorie = int(order[6]) - (original_calorie * original_quantity)
                        updated_dishes = ", ".join(current_items)

                        cursor.execute(
                            "UPDATE orders SET dishes_ordered = %s, total_bill = %s, total_calorie = %s WHERE order_id = %s",
                            (updated_dishes, updated_total_bill, updated_total_calorie, last_order_id),
                        )
                        db.commit()

                        total_bill = updated_total_bill
                        total_calorie = updated_total_calorie
                        
                        print("Item removed successfully!")
                    else:
                        print("Error: Dish not found in menu.")
                else:
                    print("Invalid item number.")
            except ValueError:
                print("Invalid input. Please enter a valid item number.")
            except Exception as e:
                print(f"An error occurred while removing items: {e}")

        elif choice == 3:
            # Updating Quantities
            current_items = order[4].split(", ")
            print("Current Items and Quantities:")
            for idx, item in enumerate(current_items):
                print(f"{idx + 1}. {item}")

            try:
                update_idx = int(input("Enter the item number to update quantity: ")) - 1
                if 0 <= update_idx < len(current_items):
                    try:
                        dish_info = current_items[update_idx].split(":")
                        dish_name = dish_info[0]
                        original_quantity = int(dish_info[1])
                    except IndexError:
                        print("Error: Invalid format for selected item.")
                        return
                    except ValueError:
                        print("Error: Quantity is not a valid number.")
                        return

                    updated_quantity = int(input(f"Enter the new quantity for {dish_name}: "))

                    cursor.execute("SELECT price, calorie_per_serving FROM menu WHERE dish_name = %s", (dish_name,))
                    dish = cursor.fetchone()

                    if dish:
                        original_bill = float(dish[0])
                        original_calorie = int(dish[1])
                        new_bill = original_bill * updated_quantity
                        new_calorie = original_calorie * updated_quantity
                        updated_total_bill = float(order[5]) - (original_bill * original_quantity) + new_bill
                        updated_total_calorie = int(order[6]) - (original_calorie * original_quantity) + new_calorie

                        current_items[update_idx] = f"{dish_name}:{updated_quantity}"
                        updated_dishes = ", ".join(current_items)

                        cursor.execute(
                            "UPDATE orders SET dishes_ordered = %s, total_bill = %s, total_calorie = %s WHERE order_id = %s",
                            (updated_dishes, updated_total_bill, updated_total_calorie, last_order_id),
                        )
                        db.commit()

                        total_bill = updated_total_bill
                        total_calorie = updated_total_calorie
                        
                        print("Quantity updated successfully!")
                    else:
                        print("Error: Dish not found in menu.")
                else:
                    print("Invalid item number.")
            except ValueError:
                print("Invalid input. Please enter valid numbers.")
            except Exception as e:
                print(f"An error occurred while updating quantities: {e}")

        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

        # Fetch and display the updated order
        cursor.execute("SELECT * FROM orders WHERE order_id = %s", (last_order_id,))
        updated_order = cursor.fetchone()
        

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        db.close()

#To view orders
def view_orders_by_date_or_customer():
    db = connect_to_db()
    cursor = db.cursor()

    try:
        print("View orders:")
        print("1. Current Order")
        print("2. Orders till date")
        choice = input("Enter your choice (1 or 2): ")

        if choice == '1':
            # Query to get the most recent order
            cursor.execute("SELECT * FROM orders ORDER BY order_id DESC LIMIT 1")
            order = cursor.fetchone()  # Fetch only the latest order

            if order:
                headers = ['Order ID', 'Customer Name', 'Phone No', 'Order Date', 'Dishes Ordered', 'Total Bill', 'Total Calorie']
                print(tabulate([order], headers=headers, tablefmt="grid"))  # Wrap 'order' in a list to make it iterable
            else:
                print("No orders found.")

        elif choice == '2':
            # Query to fetch all unique customer names
            cursor.execute("SELECT customer_name FROM orders ORDER BY order_id DESC LIMIT 1")
            latest_order = cursor.fetchall()

            if latest_order:
                customer_name = latest_order[0]
                cursor.execute("SELECT * FROM orders WHERE customer_name = %s", (customer_name,))
                orders = cursor.fetchall()
                if orders:
                    headers = ['Order ID', 'Customer Name', 'Phone No', 'Order Date', 'Dishes Ordered', 'Total Bill', 'Total Calorie']
                    print(tabulate(orders, headers=headers, tablefmt="grid"))
                else:
                    print(f"No orders found for customer '{customer_name}'.")
            else:
                print("No orders found.")

        else:
            print("Invalid choice. Please enter 1 or 2.")

    except Exception as e:
        print(f"An error occurred while fetching orders: {e}")

    finally:
        db.commit()
        db.close()


# Main menu
def main():
    create_tables()
    while True:
        print("\n--- Main Menu ---")
        print("1. Display Menu")
        print("2. Take Order")
        print("3. Modify Order")
        print("4. View Orders")
        print("5. Exit")
    
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_menu()
        elif choice == "2":
            take_order()
        elif choice == '3':
            modify_order()
        elif choice == '4':
            view_orders_by_date_or_customer()
        elif choice == '5':
            break
        else:
            print("Invalid choice. Try again.")
        

if __name__ == "__main__":
    main()