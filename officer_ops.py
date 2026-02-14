# officer_ops.py

def login_officer(db, user_id, password):
    """
    Authenticates an Officer.

    Officer Login:
    - Inputs: User ID, Password.
    - Validation: Check if user exists AND if 'role' is 'Officer'.
    """
    try:
        query = "SELECT role FROM users WHERE user_id = ? AND password = ?"
        result = db.fetch_one(query, (user_id, password))

        if result and result[0] == 'Officer':
            return True
        return False

    except Exception as e:
        print(f"Login error: {e}")
        return False


def track_any_booking(db, b_id):
    """Fetch booking and customer details for a given Booking ID."""
    try:
        query = '''
            SELECT booking_date, receiver_name, receiver_address,
                   status, customer_id
            FROM bookings
            WHERE booking_id = ?
            ORDER BY booking_date DESC
        '''

        booking_details = db.fetch_one(query, (b_id,))

        query2 = '''
            SELECT name, address
            FROM users
            WHERE user_id = ?
        '''

        customer_id = booking_details['customer_id']
        customer_details = db.fetch_one(query2, (customer_id,))

        return (booking_details, customer_details)

    except Exception:
        return (None, None)


def pickupAndUpdateDisplay(db, b_id):
    """Fetch booking details including pickup & dropoff time."""
    try:
        query = '''
            SELECT booking_date, receiver_name, receiver_address,
                   status, customer_id, pickup_time, dropoff_time
            FROM bookings
            WHERE booking_id = ?
            ORDER BY booking_date DESC
        '''

        booking_details = db.fetch_one(query, (b_id,))

        query2 = '''
            SELECT name, address
            FROM users
            WHERE user_id = ?
        '''

        cust_id = booking_details['customer_id']
        user_details = db.fetch_one(query2, (cust_id,))

        return (booking_details, user_details)

    except Exception:
        return (None, None)


def view_all_bookings(db):
    """
    Retrieves all bookings for the Officer Dashboard.

    Booking History - Officer:
    - Display details: Customer ID, Booking ID, Date,
      Receiver Name, Address, Amount, Status.
    - Sorting: Descending order of booking date.
    """
    query = '''
        SELECT customer_id, booking_id, booking_date,
               receiver_name, receiver_address,
               service_cost, status
        FROM bookings
        ORDER BY booking_date DESC
    '''

    results = db.fetch_all(query)
    return results


def update_booking_status(db, booking_id, new_status):
    """
    Updates the delivery status of a parcel.

    Update Booking Status:
    - Input: Booking ID.
    - Validation: Status must be one of:
      'Booked', 'In Transit', 'Delivered', 'Returned'.
    - Action: Update the 'status' column in database.
    """
    valid_statuses = ["Booked", "In Transit", "Delivered", "Returned"]

    if new_status not in valid_statuses:
        print(f"Error: Invalid status. Must be one of {valid_statuses}")
        return False

    try:
        query = "UPDATE bookings SET status = ? WHERE booking_id = ?"
        cursor = db.execute_query(query, (new_status, booking_id))

        if cursor.rowcount == 0:
            print(f"Error: Booking ID {booking_id} not found.")
            return False

        print(f"Status of Booking ID: {booking_id} updated to '{new_status}' successfully.")
        return True

    except Exception as e:
        print(f"Update error: {e}")
        return False


def update_pickup_schedule(db, booking_id, new_pickup_time, new_dropoff_time):
    """
    Updates the Pickup and Dropoff times.

    - Input: Booking ID, New Pickup Time, New Dropoff Time.
    - Action: Update respective columns in database.
    """
    try:
        query = """
            UPDATE bookings
            SET pickup_time = ?, dropoff_time = ?
            WHERE booking_id = ?
        """

        db.execute_query(query, (new_pickup_time, new_dropoff_time, booking_id))
        print("Schedule updated successfully.")
        return True

    except Exception as e:
        print(f"Schedule update error: {e}")
        return False


def generate_invoice(db, booking_id):
    """
    Generates a text-based invoice for a specific booking.

    Generate Invoice:
    - Fetch details: Booking ID, Receiver Name/Addr/Pin/Mobile,
      Parcel Weight, Contents, Type, Cost, etc.
    - Format: Return a printable string.
    """
    query = '''
        SELECT booking_id, receiver_name, receiver_address,
               receiver_pin, receiver_mobile,
               parcel_weight, parcel_contents,
               delivery_type, service_cost, status,
               packing_preference, pickup_time,
               dropoff_time, booking_date
        FROM bookings
        WHERE booking_id = ?
    '''

    res = db.fetch_one(query, (booking_id,))

    if not res:
        return "Error: Booking ID not found."

    (b_id, name, addr, pin, mobile, weight,
     content, type_, cost, status, preference,
     pickup_time, dropoff_time, b_date) = res

    invoice = f"""
========================================
            SWIFTPOST INVOICE
========================================
Booking ID      : {b_id}
Current Status  : {status}
Booking Date    : {b_date}
----------------------------------------
RECEIVER DETAILS
Name            : {name}
Address         : {addr}, {pin}
Mobile          : {mobile}
----------------------------------------
PARCEL DETAILS
Contents        : {content}
Weight          : {weight} g
Delivery Type   : {type_}
Preference      : {preference}
Pickup Time     : {pickup_time}
Dropoff Time    : {dropoff_time}
----------------------------------------
TOTAL COST      : {cost} INR
========================================
"""

    return invoice
