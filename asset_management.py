import pyodbc
from datetime import datetime

# =============================================================================
# --- CONFIGURACIÓN DE LA CONEXIÓN A LA BASE DE DATOS ---
# Por favor, complete los detalles de su conexión a SQL Server a continuación.
# =============================================================================
# Nombre del servidor de la base de datos
SERVER = 'your_server_name.database.windows.net'
# Nombre de la base de datos
DATABASE = 'your_database_name'
# Nombre de usuario para la autenticación
UID = 'your_username'
# Contraseña para la autenticación
PWD = 'your_password'
# Driver de ODBC para SQL Server (puede variar según la instalación)
DRIVER = '{ODBC Driver 17 for SQL Server}'

# Cadena de conexión (no es necesario modificarla si los detalles anteriores son correctos)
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
        print(f"Error de conexión a la base de datos: {sqlstate}")
        print("Asegúrese de que los detalles de conexión en el script 'asset_management.py' son correctos.")
        return None

def initialize_database():
    """
    Connects to the SQL Server and ensures the ActivosFijos table exists.
    """
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()

            # SQL Server specific syntax to check if a table exists
            table_check_query = "IF OBJECT_ID('ActivosFijos', 'U') IS NULL"

            # SQL Server table creation syntax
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

            # Execute the table creation only if the table does not exist
            cursor.execute(f"{table_check_query} {create_table_query}")

            conn.commit()
            print("Base de datos y tabla 'ActivosFijos' verificadas correctamente.")

        except pyodbc.Error as ex:
            print(f"Error al inicializar la base de datos: {ex}")
        finally:
            conn.close()

def create_asset():
    """Prompts for new asset details and saves them to the SQL Server database."""
    try:
        name = input("Ingrese el nombre del activo: ")
        acquisition_date_str = input("Ingrese la fecha de adquisición (YYYY-MM-DD): ")
        acquisition_date = datetime.strptime(acquisition_date_str, '%Y-%m-%d').date()
        original_value = float(input("Ingrese el valor original: "))
        useful_life_years = int(input("Ingrese la vida útil en años: "))
        location = input("Ingrese la ubicación del activo: ")

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            # SQL Server uses '?' as a parameter marker
            sql_insert_query = """
            INSERT INTO ActivosFijos (name, acquisition_date, original_value, useful_life_years, location)
            VALUES (?, ?, ?, ?, ?);
            """
            cursor.execute(sql_insert_query, name, acquisition_date, original_value, useful_life_years, location)
            conn.commit()
            print("Activo creado exitosamente.")
            conn.close()

    except ValueError:
        print("Entrada no válida. Verifique el formato de fechas y números.")
    except Exception as e:
        print(f"Ocurrió un error al crear el activo: {e}")

def view_assets():
    """Retrieves and displays all active assets from the SQL Server database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM ActivosFijos WHERE current_status = 'Active'")
            assets = cursor.fetchall()

            if not assets:
                print("No se encontraron activos activos.")
                return

            print("\n--- Activos Activos ---")
            header = ("ID", "Nombre", "Fecha de Adquisición", "Valor Original", "Vida Útil", "Método de Depreciación", "Depreciación Acumulada", "Estado", "Ubicación")
            print(f"{header[0]:<5} {header[1]:<20} {header[2]:<25} {header[3]:<15} {header[4]:<15} {header[5]:<25} {header[6]:<25} {header[7]:<10} {header[8]:<20}")
            print("-" * 170)

            for asset in assets:
                print(f"{asset.asset_id:<5} {asset.name:<20} {asset.acquisition_date:<25} {asset.original_value:<15.2f} {asset.useful_life_years:<15} {asset.depreciation_method:<25} {asset.accumulated_depreciation:<25.2f} {asset.current_status:<10} {asset.location:<20}")

        except pyodbc.Error as ex:
            print(f"Error al ver los activos: {ex}")
        finally:
            conn.close()

def update_asset_details():
    """Updates the location and status of an asset by its ID in the SQL Server database."""
    try:
        asset_id = int(input("Ingrese el ID del activo a actualizar: "))
        new_location = input("Ingrese la nueva ubicación: ")
        new_status = input("Ingrese el nuevo estado (use terminos en Inglés como 'Active', 'In Repair'): ")

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            sql_update_query = "UPDATE ActivosFijos SET location = ?, current_status = ? WHERE asset_id = ?;"
            cursor.execute(sql_update_query, new_location, new_status, asset_id)
            conn.commit()

            if cursor.rowcount == 0:
                print(f"No se encontró ningún activo con el ID: {asset_id}")
            else:
                print("Detalles del activo actualizados exitosamente.")
            conn.close()

    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error al actualizar el activo: {e}")

def deactivate_asset():
    """Changes an asset's status to 'Retired' or 'Sold' in the SQL Server database."""
    try:
        asset_id = int(input("Ingrese el ID del activo a desactivar: "))
        print("Seleccione el nuevo estado:")
        print("1. Retirado")
        print("2. Vendido")
        choice = input("Ingrese su elección (1-2): ")

        new_status = ''
        if choice == '1':
            new_status = 'Retired'
        elif choice == '2':
            new_status = 'Sold'
        else:
            print("Elección no válida. Ingrese 1 o 2.")
            return

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            sql_deactivate_query = "UPDATE ActivosFijos SET current_status = ? WHERE asset_id = ?;"
            cursor.execute(sql_deactivate_query, new_status, asset_id)
            conn.commit()

            if cursor.rowcount == 0:
                print(f"No se encontró ningún activo con el ID: {asset_id}")
            else:
                print("Activo desactivado exitosamente.")
            conn.close()

    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error al desactivar el activo: {e}")

def calculate_depreciation_report():
    """Calculates and displays the annual depreciation report from the SQL Server database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql_select_query = "SELECT asset_id, name, acquisition_date, original_value, useful_life_years, accumulated_depreciation FROM ActivosFijos WHERE current_status = 'Active'"
            cursor.execute(sql_select_query)
            assets = cursor.fetchall()

            if not assets:
                print("No se encontraron activos para generar un reporte de depreciación.")
                return

            print("\n--- Reporte Anual de Depreciación ---")
            current_year = datetime.now().year
            print(f"--- Año Fiscal: {current_year} ---")
            header = ("ID", "Nombre", "Valor Original", "Vida Útil (Años)", "Depreciación Anual", "Depreciación Acumulada", "Valor Contable")
            print(f"{header[0]:<5} {header[1]:<20} {header[2]:<15} {header[3]:<20} {header[4]:<20} {header[5]:<25} {header[6]:<15}")
            print("-" * 130)

            total_annual_depreciation = 0.0
            updates_to_persist = []

            for asset in assets:
                original_value = float(asset.original_value)
                useful_life = asset.useful_life_years
                accum_dep = float(asset.accumulated_depreciation)

                annual_depreciation = original_value / useful_life if useful_life > 0 else 0

                if (accum_dep + annual_depreciation) > original_value:
                    annual_depreciation = original_value - accum_dep

                if accum_dep >= original_value:
                    annual_depreciation = 0

                new_accumulated_depreciation = accum_dep + annual_depreciation
                book_value = original_value - new_accumulated_depreciation
                total_annual_depreciation += annual_depreciation

                print(f"{asset.asset_id:<5} {asset.name:<20} {original_value:<15.2f} {useful_life:<20} {annual_depreciation:<20.2f} {new_accumulated_depreciation:<25.2f} {book_value:<15.2f}")

                updates_to_persist.append((new_accumulated_depreciation, asset.asset_id))

            # Persist all updates in a single transaction
            sql_update_depreciation = "UPDATE ActivosFijos SET accumulated_depreciation = ? WHERE asset_id = ?;"
            cursor.executemany(sql_update_depreciation, updates_to_persist)
            conn.commit()

            print("-" * 130)
            print(f"Gasto Total de Depreciación Anual para {current_year}: {total_annual_depreciation:.2f}")

        except pyodbc.Error as ex:
            print(f"Error al calcular la depreciación: {ex}")
        finally:
            conn.close()

def main_menu():
    """Displays the main menu and handles user input."""
    while True:
        print("\nSistema de Gestión de Activos Fijos:")
        print("1. Agregar Nuevo Activo")
        print("2. Ver Inventario de Activos")
        print("3. Actualizar detalles del activo (ubicación, estado)")
        print("4. Desactivar un activo")
        print("5. Calcular reporte anual de depreciación")
        print("6. Salir")

        choice = input("Ingrese su elección (1-6): ")

        if choice == '1':
            create_asset()
        elif choice == '2':
            view_assets()
        elif choice == '3':
            update_asset_details()
        elif choice == '4':
            deactivate_asset()
        elif choice == '5':
            calculate_depreciation_report()
        elif choice == '6':
            print("Saliendo de la aplicación.")
            break
        else:
            print("Elección no válida. Ingrese un número entre 1 y 6.")

if __name__ == '__main__':
    initialize_database()
    main_menu()
