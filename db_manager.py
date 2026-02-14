import sqlite3

class DBManager:
    def __init__(self, db_name="swiftpost.db"):
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        """
        TABLE 1: USERS
        - User ID (Primary Key)
        - Customer Name (Max 50 chars)
        - Email, Mobile (10 digits), Address (with ZIP)
        - Password (Max 30 chars)
        - Role (To distinguish Customer vs Officer)
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                mobile TEXT,
                address TEXT,
                password TEXT,
                role TEXT
            )
        ''')

        """
        TABLE 2: BOOKINGS
        - Booking ID (Auto-generated)
        - Receiver Details: Name, Address, Pin, Mobile
        - Parcel Details: Weight, Contents, Delivery Type, Packing, Pickup/Dropoff Time
        - Calculated Fields: Service Cost, Status (default 'Booked'), Date
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT,
                receiver_name TEXT,
                receiver_address TEXT,
                receiver_pin TEXT,
                receiver_mobile TEXT,
                parcel_weight REAL,
                parcel_contents TEXT,
                delivery_type TEXT,
                packing_preference TEXT,
                pickup_time TEXT,
                dropoff_time TEXT,
                service_cost REAL,
                status TEXT DEFAULT 'Booked',
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(customer_id) REFERENCES users(user_id)
            )
        ''')

        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (user_id, name, email, mobile, address, password, role)
                VALUES ('admin', 'Admin', 'admin@swiftpost.com', '+91 9999999999', 'HQ Address', 'Admin@123', 'Officer')
            ''')
        except Exception as e:
            pass

        self.conn.commit()

    def execute_query(self, query, params=()):
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor

    def fetch_all(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def fetch_one(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def close(self):
        self.conn.close()