import sys
from db_manager import DBManager
import validators
import customer_ops
import officer_ops

def main():
    db = DBManager()

    print("==========================================")
    print(" WELCOME TO SWIFTPOST CONSOLE SYSTEM ")
    print("==========================================")

    while True:
        print("\n--- MAIN MENU ---")
        print("1. Customer Registration")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == '1':
            handle_registration(db)
        elif choice == '2':
            handle_login(db)
        elif choice == '3':
            print("Exiting system. Goodbye!")
            db.close()
            sys.exit()
        else:
            print("Invalid choice. Please try again.")

def handle_registration(db):
    """
    Handles the user input flow for registering a new customer.
    Uses 'validators.py' to check inputs before sending to DB.
    """
    print("\n--- CUSTOMER REGISTRATION ---")

    name = input("Enter Full Name: ")
    if not validators.validate_name(name):
        print("Error: Name too long or empty.")
        return

    user_id = input("Enter User ID (5-20 chars): ")
    if not validators.validate_user_id(user_id):
        print("Error: User ID must be between 5 and 20 characters.")
        return

    email = input("Enter Email: ")
    if not validators.validate_email(email):
        print("Error: Invalid email format.")
        return

    code = input("Enter Country code (+XX): ")
    if not validators.validate_country_code(code):
        print("Error: Country code should be of format +XX.")
        return

    mobile = input("Enter Mobile Number (10 digits): ")
    if not validators.validate_mobile(mobile):
        print("Error: Mobile number must be exactly 10 digits.")
        return

    complete_mobile = code + " " + mobile
    address = input("Enter Complete Address: ")

    print("Password Requirements: Max 30 chars, 1 Upper, 1 Lower, 1 Special Char")
    password = input("Enter Password: ")
    if not validators.validate_password(password):
        print("Error: Password does not meet complexity requirements.")
        return

    confirm_password = input("Confirm Password: ")
    if confirm_password != password:
        print("Error: Password does not match.")
        return

    customer_ops.register_customer(db, user_id, name, email, complete_mobile, address, password)

def handle_login(db):
    """
    Handles login flow. Determines if user is Customer or Officer
    and directs them to the correct menu.
    """
    print("\n--- LOGIN ---")
    user_id = input("User ID: ")
    password = input("Password: ")

    if officer_ops.login_officer(db, user_id, password):
        print(f"Welcome Officer {user_id}!")
        officer_menu(db, user_id)
        return

    query = "SELECT role FROM users WHERE user_id = ? AND password = ?"
    user = db.fetch_one(query, (user_id, password))

    if user and user[0] == 'Customer':
        print(f"Welcome Customer {user_id}!")
        customer_menu(db, user_id)
    else:
        print("Invalid Credentials or User does not exist.")

# ---------------------------------------------------------
# CUSTOMER MENUS
# ---------------------------------------------------------

def customer_menu(db, customer_id):
    while True:
        print(f"\n--- CUSTOMER DASHBOARD ({customer_id}) ---")
        print("1. Book a Service")
        print("2. Track Your Bookings")
        print("3. View My Booking History")
        print("4. Generate Invoice")
        print("5. Contact Support")
        print("6. Logout")

        choice = input("Select Option: ").strip()

        if choice == '1':
            sender_details = customer_ops.get_sender_details(db, customer_id)
            print("\n--- SENDER DETAILS ---")
            print(f"Name: {sender_details['name']}")
            print(f"Address: {sender_details['address']}")
            print(f"Contact Details: {sender_details['mobile']}")

            print("\n--- BOOKING PARCEL ---")
            rec_name = input("Receiver Name: ")
            rec_addr = input("Receiver Address: ")
            rec_pin = input("Receiver PIN: ")
            rec_mobile = input("Receiver Mobile: ")

            p_weight = input("Parcel Weight (grams): ")
            p_content = input("Content Description: ")
            p_type = input("Delivery Type (Standard/Express): ")
            p_packing = input("Packing Preference: ")
            p_pickup = input("Pickup Time: ")
            p_dropoff = input("Dropoff Time: ")

            receiver_data = {'name': rec_name, 'address': rec_addr, 'pin': rec_pin, 'mobile': rec_mobile}
            parcel_data = {
                'weight': p_weight, 'content': p_content, 'type': p_type,
                'packing': p_packing, 'pickup': p_pickup, 'dropoff': p_dropoff
            }
            customer_ops.book_service(db, customer_id, receiver_data, parcel_data)

        elif choice == '2':
            b_id = input("Enter Booking ID for Tracking: ")
            cust_details, rec_details = customer_ops.track_my_booking(db, b_id, customer_id)
            if not rec_details:
                print("Booking not found.")
            else:
                print(f"{'Booking ID':<10} | {'FullName':<20} | {'Address':<25} | {'Rec_Name':<20} | {'Rec_Address':<35} | {'Date of Booking':<20} | {'Status':<10}")
                print("-" * 150)
                print(f"{b_id:<10} | {cust_details['name']:<20} | {cust_details['address']:<25} | {rec_details['receiver_name']:<20} | {rec_details['receiver_address']:<35} | {rec_details['booking_date']:<20} | {rec_details['status']:<10}")

        elif choice == '3':
            print("\n--- MY BOOKING HISTORY ---")
            booking_details = customer_ops.view_my_history(db, customer_id)
            if not booking_details:
                print("No bookings found.")
            else:
                print(f"{'Customer ID':<12} | {'Booking ID':<12} | {'Booking Date':<20} | {'Receiver Name':<20} | {'Delivered address':<35} | {'Amount':<10} | {'Status':<10}")
                print("-" * 150)
                for booking in booking_details:
                    print(f"{customer_id:<12} | {booking['booking_id']:<12} | {booking['booking_date']:<20} | {booking['receiver_name']:<20} | {booking['receiver_address']:<35} | {booking['service_cost']:<10} | {booking['status']:<10}")

        elif choice == '4':
            b_id = input("Enter Booking ID for Invoice: ")
            invoice_text = customer_ops.generate_invoice(db, b_id, customer_id)
            print(invoice_text)

        elif choice == '5':
            print("For help please reach out to 1800-2300-2500")

        elif choice == '6':
            print("Logging out...")
            break
        else:
            print("Invalid Option.")

# ---------------------------------------------------------
# OFFICER MENUS
# ---------------------------------------------------------

def officer_menu(db, officer_id):
    while True:
        print(f"\n--- OFFICER DASHBOARD ({officer_id}) ---")
        print("1. Book A Service")
        print("2. Track Any Bookings")
        print("3. View All Bookings")
        print("4. Update PickUp And Drop")
        print("5. Update Booking Status")
        print("6. Generate Invoice")
        print("7. Logout")

        choice = input("Select Option: ").strip()

        if choice == '1':
            print("\n--- BOOKING PARCEL ---")
            rec_name = input("Receiver Name: ")
            rec_addr = input("Receiver Address: ")
            rec_pin = input("Receiver PIN: ")
            rec_mobile = input("Receiver Mobile: ")

            p_weight = input("Parcel Weight (grams): ")
            p_content = input("Content Description: ")
            p_type = input("Delivery Type (Standard/Express): ")
            p_packing = input("Packing Preference: ")
            p_pickup = input("Pickup Time: ")
            p_dropoff = input("Dropoff Time: ")

            receiver_data = {'name': rec_name, 'address': rec_addr, 'pin': rec_pin, 'mobile': rec_mobile}
            parcel_data = {
                'weight': p_weight, 'content': p_content, 'type': p_type,
                'packing': p_packing, 'pickup': p_pickup, 'dropoff': p_dropoff
            }
            customer_ops.book_service(db, officer_id, receiver_data, parcel_data)

        elif choice == '2':
            b_id = input("Enter Booking ID for Tracking: ")
            booking_details, customer_details = officer_ops.track_any_booking(db, b_id)
            if not (booking_details and customer_details):
                print("Booking not found.")
            else:
                print(f"{'Booking ID':<10} |{'FullName':<20} |{'Address':<35} |{'Rec_Name':<20} |{'Rec_Address':<35} |{'Date of Booking':<20} |{'Status':<10}")
                print("-" * 170)
                print(f"{b_id:<10} |{customer_details['name']:<20} |{customer_details['address']:<35} |{booking_details['receiver_name']:<20} |{booking_details['receiver_address']:<35} |{booking_details['booking_date']:<20} |{booking_details['status']:<10}")

        elif choice == '3':
            print("\n--- ALL BOOKINGS ---")
            booking_details = officer_ops.view_all_bookings(db)
            if not booking_details:
                print("No bookings in system.")
            else:
                print(f"{'Customer_ID':<15} | {'Booking_ID':<12} | {'Booking_Date':<20} | {'Receiver_Name':<20} | {'Delivered_Address':<35} | {'Amount':<5} | {'Status':<10}")
                print("-" * 170)
                for booking in booking_details:
                    print(f"{booking['customer_id']:<15} | {booking['booking_id']:<12} | {booking['booking_date']:<20} | {booking['receiver_name']:<20} | {booking['receiver_address']:<35} | {booking['service_cost']:<5} | {booking['status']:<10}")

        elif choice == '4':
            b_id = input("Enter Booking ID to Update: ")
            booking_details, user_details = officer_ops.pickupAndUpdateDisplay(db, b_id)
            if not (booking_details and user_details):
                print("Booking not found.")
            else:
                print(f"{'Booking ID':<10} |{'FullName':<10} |{'Address':<35} |{'Rec_Name':<20} |{'Rec_Address':<35} |{'Date of Booking':<20} |{'Status':<10} |{'PickUp_Time':<12} |{'DropOff_Time':<15}")
                print("-" * 175)
                print(f"{b_id:<10} |{user_details['name']:<10} |{user_details['address']:<35} |{booking_details['receiver_name']:<20} |{booking_details['receiver_address']:<35} |{booking_details['booking_date']:<20} |{booking_details['status']:<10} |{booking_details['pickup_time']:<12} |{booking_details['dropoff_time']:<15}")
                
                pickup_time = input("Enter New Pickup Time (HH:MM): ")
                dropoff_time = input("Enter New Drop Time (HH:MM): ")
                officer_ops.update_pickup_schedule(db, b_id, pickup_time, dropoff_time)

        elif choice == '5':
            b_id = input("Enter Booking ID to update: ")
            booking_details, customer_details = officer_ops.track_any_booking(db, b_id)
            if not (booking_details and customer_details):
                print("Booking not found.")
            else:
                print(f"{'Booking ID':<10} |{'FullName':<10} |{'Address':<25} |{'Rec_Name':<20} |{'Rec_Address':<35} |{'Date of Booking':<20} |{'Status':<10}")
                print("-" * 130)
                print(f"{b_id:<10} |{customer_details['name']:<10} |{customer_details['address']:<25} |{booking_details['receiver_name']:<20} |{booking_details['receiver_address']:<35} |{booking_details['booking_date']:<20} |{booking_details['status']:<10}")
                
                print("Statuses: Booked | In Transit | Delivered | Returned")
                new_status = input("Enter New Status: ")
                officer_ops.update_booking_status(db, b_id, new_status)

        elif choice == '6':
            b_id = input("Enter Booking ID for Invoice: ")
            invoice_text = officer_ops.generate_invoice(db, b_id)
            print(invoice_text)

        elif choice == '7':
            print("Logging out...")
            break
        else:
            print("Invalid Option.")

if __name__ == "__main__":
    main()