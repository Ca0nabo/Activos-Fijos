import pyodbc

# =============================================================================
# --- DATABASE CONNECTION CONFIGURATION ---
# Please fill in your SQL Server connection details below.
# =============================================================================
SERVER = 'your_server_name.database.windows.net'
DATABASE = 'your_database_name'
UID = 'your_username'
PWD = 'your_password'
DRIVER = '{ODBC Driver 17 for SQL Server}'

connection_string = (
    f'DRIVER={DRIVER};'
    f'SERVER=tcp:{SERVER},1433;'
    f'DATABASE={DATABASE};'
    f'UID={UID};'
    f'PWD={PWD}'
)

def get_db_connection():
    """Establishes and returns a connection to the SQL Server database."""
    try:
        conn = pyodbc.connect(connection_string)
        return conn
    except pyodbc.Error as ex:
        sqlstate = ex.args[0]
        print(f"Database connection error: {sqlstate}")
        print("Please ensure the connection details in 'database_manager.py' are correct.")
        return None

def initialize_database():
    """Connects to the SQL Server and ensures the ActivosFijos table exists."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            table_check_query = "IF OBJECT_ID('ActivosFijos', 'U') IS NULL"
            create_table_query = """
            CREATE TABLE ActivosFijos (
                asset_id INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(255) NOT NULL,
                acquisition_date DATE NOT NULL,
                original_value DECIMAL(18, 2) NOT NULL,
                useful_life_years INT NOT NULL,
                depreciation_method NVARCHAR(50) DEFAULT 'Straight-Line',
                accumulated_depreciation DECIMAL(18, 2) DEFAULT 0.0,
                current_status NVARCHAR(50) DEFAULT 'Active',
                location NVARCHAR(255)
            );
            """
            cursor.execute(f"{table_check_query} {create_table_query}")
            conn.commit()
            print("Database and 'ActivosFijos' table verified successfully.")
        except pyodbc.Error as ex:
            print(f"Error initializing the database: {ex}")
        finally:
            conn.close()

def add_asset(name, acquisition_date, original_value, useful_life_years, location):
    """Adds a new asset to the database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql_insert_query = """
            INSERT INTO ActivosFijos (name, acquisition_date, original_value, useful_life_years, location)
            VALUES (?, ?, ?, ?, ?);
            """
            cursor.execute(sql_insert_query, name, acquisition_date, original_value, useful_life_years, location)
            conn.commit()
            return True
        except pyodbc.Error as ex:
            print(f"Error adding asset: {ex}")
            return False
        finally:
            conn.close()

def get_active_assets():
    """Retrieves all active assets from the database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM ActivosFijos WHERE current_status = 'Active'")
            return cursor.fetchall()
        except pyodbc.Error as ex:
            print(f"Error retrieving assets: {ex}")
            return []
        finally:
            conn.close()

def update_asset(asset_id, new_location, new_status):
    """Updates an asset's location and status."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql_update_query = "UPDATE ActivosFijos SET location = ?, current_status = ? WHERE asset_id = ?;"
            cursor.execute(sql_update_query, new_location, new_status, asset_id)
            conn.commit()
            return cursor.rowcount > 0
        except pyodbc.Error as ex:
            print(f"Error updating asset: {ex}")
            return False
        finally:
            conn.close()

def deactivate_asset(asset_id, new_status):
    """Deactivates an asset by updating its status."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql_deactivate_query = "UPDATE ActivosFijos SET current_status = ? WHERE asset_id = ?;"
            cursor.execute(sql_deactivate_query, new_status, asset_id)
            conn.commit()
            return cursor.rowcount > 0
        except pyodbc.Error as ex:
            print(f"Error deactivating asset: {ex}")
            return False
        finally:
            conn.close()

def update_depreciation(updates_to_persist):
    """Persists updated accumulated depreciation for multiple assets in a single transaction."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql_update_depreciation = "UPDATE ActivosFijos SET accumulated_depreciation = ? WHERE asset_id = ?;"
            cursor.executemany(sql_update_depreciation, updates_to_persist)
            conn.commit()
        except pyodbc.Error as ex:
            print(f"Error updating depreciation: {ex}")
        finally:
            conn.close()

def search_asset(search_term):
    """Searches for an asset by its ID or name."""
    conn = get_db_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor()
        if search_term.isdigit():
            # Search by ID if the term is a number
            cursor.execute("SELECT * FROM ActivosFijos WHERE asset_id = ?", int(search_term))
        else:
            # Search by name using a LIKE query for partial matches
            cursor.execute("SELECT * FROM ActivosFijos WHERE name LIKE ?", f"%{search_term}%")
        return cursor.fetchall()
    except pyodbc.Error as ex:
        print(f"Error searching for asset: {ex}")
        return []
    finally:
        conn.close()

def get_asset_deprecation_history(asset_id):
    """
    Retrieves and calculates the annual depreciation history for a specific asset.
    This function simulates the history as there is no dedicated history table.
    """
    conn = get_db_connection()
    if not conn:
        return None, []

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ActivosFijos WHERE asset_id = ?", asset_id)
        asset_data = cursor.fetchone()

        if not asset_data:
            return None, []

        from asset import Asset
        asset = Asset(asset_data)

        history = []
        # Calculate what the accumulated depreciation would have been year by year
        annual_dep = asset.original_value / asset.useful_life_years
        current_accumulated = 0

        for year in range(1, asset.useful_life_years + 1):
            current_accumulated += annual_dep
            if current_accumulated > asset.original_value:
                current_accumulated = asset.original_value

            book_value = asset.original_value - current_accumulated

            history.append({
                "year": asset.acquisition_date.year + year,
                "annual_depreciation": annual_dep,
                "accumulated_depreciation": current_accumulated,
                "book_value": book_value
            })

            if book_value <= 0:
                break # Stop if fully depreciated

        return asset, history

    except pyodbc.Error as ex:
        print(f"Error retrieving asset history: {ex}")
        return None, []
    finally:
        conn.close()
