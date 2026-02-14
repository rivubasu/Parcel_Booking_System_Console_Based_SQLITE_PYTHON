# customer_ops.py

def register_customer(db, user_id, name, email, mobile, address, password):
    """
    Registers a new customer into the system.

    Registration:
    - Inputs: Name, Email, Mobile, Address, User ID, Password.
    - Role: Must be automatically set to 'Customer'.
    """
    try:
        query = '''
            INSERT INTO users (user_id, name, email, mobile, address, password, role)
            VALUES (?, ?, ?, ?, ?, ?, 'Customer')
        '''
        db.execute_query(query, (user_id, name, email, mobile, address, password))
        print("Registration successful! You can now log in.")
        return True
    except Exception as e:
        print(f"Error registering user: {e}")
        return False


def calculate_service_cost(weight, delivery_type):
    """
    Calculates the service cost based on weight and delivery type.

    Service Cost:
    - Base rate calculation per gram.
    - Express delivery adds extra charges.
    """
    try:
        weight_val = float(weight)
        cost = weight_val * 0.5  # 0.5 per gram

        if delivery_type.lower() == 'express':
            cost += 100

        return cost
    except ValueError:
        return 0.0


def get_sender_details(db, customer_id):
    """
    Retrieves the sender details for the given customer.

    - Display details: name, address, mobile.
    """
    try:
        query = '''
            SELECT name, address, mobile
            FROM users
            WHERE user_id = ?
        '''
        sendr_result = db.fetch_one(query, (customer_id,))
        return sendr_result
    except Exception:
        print(f"Customer {customer_id} does not exist.")
        return None


def book_service(db, customer_id, receiver_data, parcel_data):
    """
    Creates a new booking for the logged-in customer.

    Service booking:
    - Capture Receiver Details: Name, Address, Pin, Mobile.
    - Capture Parcel Details: Weight, Contents, Delivery Type,
      Packing, Pickup Time, Dropoff Time.
    - System must calculate 'Par Service Cost'.
    """

    rec_name = receiver_data.get('name')
    rec_addr = receiver_data.get('address')
    rec_pin = receiver_data.get('pin')
    rec_mobile = receiver_data.get('mobile')

    p_weight = parcel_data.get('weight')
    p_content = parcel_data.get('content')
    p_type = parcel_data.get('type')
    p_packing = parcel_data.get('packing')
    p_pickup = parcel_data.get('pickup')
    p_dropoff = parcel_data.get('dropoff')

    cost = calculate_service_cost(p_weight, p_type)

    try:
        query = '''
            INSERT INTO bookings (
                customer_id, receiver_name, receiver_address, receiver_pin,
                receiver_mobile, parcel_weight, parcel_contents, delivery_type,
                packing_preference, pickup_time, dropoff_time, service_cost, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Booked')
        '''

        params = (
            customer_id, rec_name, rec_addr, rec_pin, rec_mobile,
            p_weight, p_content, p_type, p_packing,
            p_pickup, p_dropoff, cost
        )

        db.execute_query(query, params)

        query2 = '''
            SELECT booking_id FROM bookings
            ORDER BY booking_date DESC LIMIT 1
        '''
        res = db.fetch_one(query2)

        print(f"Booking successful! Your booking ID: {res[0]} | Estimated Cost: {cost}")
        return True

    except Exception as e:
        print(f"Error booking service: {e}")
        return False


def track_my_booking(db, b_id, customer_id):
    cust_query = '''
        SELECT name, address
        FROM users
        WHERE user_id = ?
    '''
    cust_result = db.fetch_one(cust_query, (customer_id,))

    query = '''
        SELECT booking_date, receiver_name, receiver_address, status
        FROM bookings
        WHERE customer_id = ? AND booking_id = ?
        ORDER BY booking_date DESC
    '''
    results = db.fetch_one(query, (customer_id, b_id))

    return (cust_result, results)


def view_my_history(db, customer_id):
    """
    Retrieves the booking history for a specific customer.

    Booking History - Customer:
    - Display details: Booking ID, Booking Date, Receiver Name,
      Delivered Address, Amount, Status.
    - Sorting: descending order of booking.
    """
    query = '''
        SELECT booking_id, booking_date, receiver_name,
               receiver_address, service_cost, status
        FROM bookings
        WHERE customer_id = ?
        ORDER BY booking_date DESC
    '''
    results = db.fetch_all(query, (customer_id,))
    return results


def generate_invoice(db, booking_id, customer_id):
    """
    Generates a text-based invoice for a specific booking.

    Generate Invoice:
    - Fetch details: Booking ID, Receiver Name/Addr/Pin/Mobile,
      Parcel Weight, Contents, Type, Cost, etc.
    - Format: Return a printable string.
    """

    query = '''
        SELECT booking_id, receiver_name, receiver_address,
               receiver_pin, receiver_mobile, parcel_weight,
               parcel_contents, delivery_type, service_cost,
               status, packing_preference, pickup_time,
               dropoff_time, booking_date
        FROM bookings
        WHERE booking_id = ? AND customer_id = ?
    '''

    res = db.fetch_one(query, (booking_id, customer_id))

    if not res:
        return "Error: Booking ID not found."

    (b_id, name, addr, pin, mobile, weight, content,
     type_, cost, status, preference,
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
