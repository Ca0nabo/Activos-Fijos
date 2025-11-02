import sqlite3
from datetime import datetime

def initialize_database():
    """Initializes the SQLite database and creates the fixed_assets table."""
    conn = sqlite3.connect('fixed_assets.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fixed_assets (
            asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            acquisition_date TEXT NOT NULL,
            original_value REAL NOT NULL,
            useful_life_years INTEGER NOT NULL,
            depreciation_method TEXT DEFAULT 'Straight-Line',
            accumulated_depreciation REAL DEFAULT 0.0,
            current_status TEXT DEFAULT 'Active',
            location TEXT
        )
    ''')
    conn.commit()
    conn.close()

def create_asset():
    """Prompts the user for new asset details and saves them to the database."""
    try:
        name = input("Ingrese el nombre del activo: ")
        acquisition_date_str = input("Ingrese la fecha de adquisición (YYYY-MM-DD): ")
        # Validate date format
        acquisition_date = datetime.strptime(acquisition_date_str, '%Y-%m-%d').date()
        original_value = float(input("Ingrese el valor original: "))
        useful_life_years = int(input("Ingrese la vida útil en años: "))
        location = input("Ingrese la ubicación del activo: ")

        conn = sqlite3.connect('fixed_assets.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO fixed_assets (name, acquisition_date, original_value, useful_life_years, location)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, acquisition_date, original_value, useful_life_years, location))
        conn.commit()
        conn.close()
        print("Activo creado exitosamente.")
    except ValueError:
        print("Entrada no válida. Verifique el formato de fechas y números.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def view_assets():
    """Retrieves and displays all active assets from the database."""
    try:
        conn = sqlite3.connect('fixed_assets.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM fixed_assets WHERE current_status = 'Active'")
        assets = cursor.fetchall()
        conn.close()

        if not assets:
            print("No se encontraron activos activos.")
            return

        print("\\n--- Activos Activos ---")
        header = ("ID", "Nombre", "Fecha de Adquisición", "Valor Original", "Vida Útil", "Método de Depreciación", "Depreciación Acumulada", "Estado", "Ubicación")
        print(f"{header[0]:<5} {header[1]:<20} {header[2]:<25} {header[3]:<15} {header[4]:<15} {header[5]:<25} {header[6]:<25} {header[7]:<10} {header[8]:<20}")
        print("-" * 170)

        for asset in assets:
            print(f"{asset[0]:<5} {asset[1]:<20} {asset[2]:<25} {asset[3]:<15.2f} {asset[4]:<15} {asset[5]:<25} {asset[6]:<25.2f} {asset[7]:<10} {asset[8]:<20}")

    except Exception as e:
        print(f"Ocurrió un error: {e}")

def update_asset_details():
    """Updates the location and status of an asset by its ID."""
    try:
        asset_id = int(input("Ingrese el ID del activo a actualizar: "))
        new_location = input("Ingrese la nueva ubicación: ")
        new_status = input("Ingrese el nuevo estado (use terminos en Inglés como 'Active', 'In Repair'): ")

        conn = sqlite3.connect('fixed_assets.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE fixed_assets
            SET location = ?, current_status = ?
            WHERE asset_id = ?
        ''', (new_location, new_status, asset_id))
        conn.commit()

        if cursor.rowcount == 0:
            print(f"No se encontró ningún activo con el ID: {asset_id}")
        else:
            print("Detalles del activo actualizados exitosamente.")

        conn.close()
    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def deactivate_asset():
    """Changes an asset's status to 'Retired' or 'Sold'."""
    try:
        asset_id = int(input("Ingrese el ID del activo a desactivar: "))
        print("Seleccione el nuevo estado:")
        print("1. Retirado")
        print("2. Vendido")
        choice = input("Ingrese su elección (1-2): ")

        if choice == '1':
            new_status = 'Retired'
        elif choice == '2':
            new_status = 'Sold'
        else:
            print("Elección no válida. Ingrese 1 o 2.")
            return

        conn = sqlite3.connect('fixed_assets.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE fixed_assets
            SET current_status = ?
            WHERE asset_id = ?
        ''', (new_status, asset_id))
        conn.commit()

        if cursor.rowcount == 0:
            print(f"No se encontró ningún activo con el ID: {asset_id}")
        else:
            print("Activo desactivado exitosamente.")

        conn.close()
    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def calculate_depreciation_report():
    """Calculates and displays the annual depreciation report for all active assets."""
    conn = None
    try:
        conn = sqlite3.connect('fixed_assets.db')
        cursor = conn.cursor()
        cursor.execute("SELECT asset_id, name, acquisition_date, original_value, useful_life_years, accumulated_depreciation FROM fixed_assets WHERE current_status = 'Active'")
        assets = cursor.fetchall()

        if not assets:
            print("No se encontraron activos para generar un reporte de depreciación.")
            return

        print("\\n--- Reporte Anual de Depreciación ---")
        current_year = datetime.now().year
        print(f"--- Año Fiscal: {current_year} ---")
        header = ("ID", "Nombre", "Valor Original", "Vida Útil (Años)", "Depreciación Anual", "Depreciación Acumulada", "Valor Contable")
        print(f"{header[0]:<5} {header[1]:<20} {header[2]:<15} {header[3]:<20} {header[4]:<20} {header[5]:<25} {header[6]:<15}")
        print("-" * 130)

        total_annual_depreciation = 0.0
        updates_to_persist = []

        for asset in assets:
            asset_id, name, acq_date_str, original_value, useful_life, accum_dep = asset

            acquisition_date = datetime.strptime(acq_date_str, '%Y-%m-%d').date()
            asset_age = (datetime.now().date() - acquisition_date).days / 365.25

            # Calculate annual depreciation using the Straight-Line method
            annual_depreciation = original_value / useful_life if useful_life > 0 else 0

            # Check if the asset has been fully depreciated
            if accum_dep >= original_value:
                annual_depreciation = 0
            # Adjust the final year's depreciation to not exceed the original value
            elif (accum_dep + annual_depreciation) > original_value:
                annual_depreciation = original_value - accum_dep

            # Do not depreciate beyond useful life
            if asset_age > useful_life:
                annual_depreciation = 0

            new_accumulated_depreciation = accum_dep + annual_depreciation
            # Calculate the asset's book value at the end of the current year
            book_value = original_value - new_accumulated_depreciation
            total_annual_depreciation += annual_depreciation

            print(f"{asset_id:<5} {name:<20} {original_value:<15.2f} {useful_life:<20} {annual_depreciation:<20.2f} {new_accumulated_depreciation:<25.2f} {book_value:<15.2f}")

            # Add the update to a list to be executed in a single transaction
            updates_to_persist.append((new_accumulated_depreciation, asset_id))

        # Persist all updates in a single transaction
        cursor.executemany('''
            UPDATE fixed_assets
            SET accumulated_depreciation = ?
            WHERE asset_id = ?
        ''', updates_to_persist)
        conn.commit()

        print("-" * 130)
        print(f"Gasto Total de Depreciación Anual para {current_year}: {total_annual_depreciation:.2f}")

    except Exception as e:
        print(f"Ocurrió un error al generar el reporte: {e}")
    finally:
        if conn:
            conn.close()

def main_menu():
    """Displays the main menu and handles user input."""
    while True:
        print("\\nSistema de Gestión de Activos Fijos:")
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
