from datetime import datetime
import database_manager
from asset import Asset

def create_asset_flow():
    """Handles the user flow for creating a new asset."""
    try:
        name = input("Ingrese el nombre del activo: ")
        acquisition_date_str = input("Ingrese la fecha de adquisición (YYYY-MM-DD): ")
        acquisition_date = datetime.strptime(acquisition_date_str, '%Y-%m-%d').date()
        original_value = float(input("Ingrese el valor original: "))
        useful_life_years = int(input("Ingrese la vida útil en años: "))
        location = input("Ingrese la ubicación del activo: ")

        if database_manager.add_asset(name, acquisition_date, original_value, useful_life_years, location):
            print("Activo creado exitosamente.")
        else:
            print("No se pudo crear el activo.")

    except ValueError:
        print("Entrada no válida. Verifique el formato de fechas y números.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def view_assets_flow():
    """Handles the user flow for viewing all active assets."""
    assets_data = database_manager.get_active_assets()
    if not assets_data:
        print("No se encontraron activos activos.")
        return

    print("\n--- Activos Activos ---")
    header = ("ID", "Nombre", "Fecha de Adquisición", "Valor Original", "Vida Útil", "Depreciación Acumulada", "Estado", "Ubicación")
    print(f"{header[0]:<5} {header[1]:<20} {header[2]:<25} {header[3]:<15} {header[4]:<15} {header[5]:<25} {header[6]:<10} {header[7]:<20}")
    print("-" * 140)

    for asset_data in assets_data:
        asset = Asset(asset_data)
        print(f"{asset.asset_id:<5} {asset.name:<20} {str(asset.acquisition_date):<25} {asset.original_value:<15.2f} {asset.useful_life_years:<15} {asset.accumulated_depreciation:<25.2f} {asset.current_status:<10} {asset.location:<20}")

def update_asset_flow():
    """Handles the user flow for updating an asset's details."""
    try:
        asset_id = int(input("Ingrese el ID del activo a actualizar: "))
        new_location = input("Ingrese la nueva ubicación: ")
        new_status = input("Ingrese el nuevo estado (use terminos en Inglés como 'Active', 'In Repair'): ")

        if database_manager.update_asset(asset_id, new_location, new_status):
            print("Detalles del activo actualizados exitosamente.")
        else:
            print(f"No se encontró ningún activo con el ID: {asset_id}")

    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def deactivate_asset_flow():
    """Handles the user flow for deactivating an asset."""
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

        if database_manager.deactivate_asset(asset_id, new_status):
            print("Activo desactivado exitosamente.")
        else:
            print(f"No se encontró ningún activo con el ID: {asset_id}")

    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def calculate_depreciation_flow():
    """Handles the user flow for the annual depreciation report."""
    assets_data = database_manager.get_active_assets()
    if not assets_data:
        print("No se encontraron activos para generar un reporte de depreciación.")
        return

    print("\n--- Reporte Anual de Depreciación ---")
    current_year = datetime.now().year
    print(f"--- Año Fiscal: {current_year} ---")
    header = ("ID", "Nombre", "Valor Original", "Depreciación Anual", "Depreciación Acumulada", "Valor Contable")
    print(f"{header[0]:<5} {header[1]:<20} {header[2]:<15} {header[3]:<20} {header[4]:<25} {header[5]:<15}")
    print("-" * 110)

    total_annual_depreciation = 0.0
    updates_to_persist = []

    for asset_data in assets_data:
        asset = Asset(asset_data)
        annual_depreciation = asset.calculate_annual_depreciation()

        new_accumulated_depreciation = asset.accumulated_depreciation + annual_depreciation
        book_value = asset.original_value - new_accumulated_depreciation
        total_annual_depreciation += annual_depreciation

        print(f"{asset.asset_id:<5} {asset.name:<20} {asset.original_value:<15.2f} {annual_depreciation:<20.2f} {new_accumulated_depreciation:<25.2f} {book_value:<15.2f}")

        if annual_depreciation > 0:
            updates_to_persist.append((new_accumulated_depreciation, asset.asset_id))

    if updates_to_persist:
        database_manager.update_depreciation(updates_to_persist)

    print("-" * 110)
    print(f"Gasto Total de Depreciación Anual para {current_year}: {total_annual_depreciation:.2f}")

def search_asset_flow():
    """Handles the user flow for searching an asset."""
    search_term = input("Ingrese el ID o nombre del activo a buscar: ")
    assets_data = database_manager.search_asset(search_term)

    if not assets_data:
        print("No se encontraron activos que coincidan con la búsqueda.")
        return

    print("\n--- Resultados de la Búsqueda ---")
    header = ("ID", "Nombre", "Fecha de Adquisición", "Valor Original", "Estado", "Ubicación")
    print(f"{header[0]:<5} {header[1]:<20} {header[2]:<25} {header[3]:<15} {header[4]:<10} {header[5]:<20}")
    print("-" * 100)

    for asset_data in assets_data:
        asset = Asset(asset_data)
        print(f"{asset.asset_id:<5} {asset.name:<20} {str(asset.acquisition_date):<25} {asset.original_value:<15.2f} {asset.current_status:<10} {asset.location:<20}")

def view_asset_deprecation_history_flow():
    """Handles the user flow for viewing the depreciation history of an asset."""
    try:
        asset_id = int(input("Ingrese el ID del activo para ver su historial de depreciación: "))
        asset, history = database_manager.get_asset_deprecation_history(asset_id)

        if not asset:
            print(f"No se encontró ningún activo con el ID: {asset_id}")
            return

        print(f"\n--- Historial de Depreciación para: {asset.name} (ID: {asset.asset_id}) ---")
        header = ("Año", "Depreciación Anual", "Depreciación Acumulada", "Valor Contable")
        print(f"{header[0]:<10} {header[1]:<20} {header[2]:<25} {header[3]:<15}")
        print("-" * 75)

        for record in history:
            print(f"{record['year']:<10} {record['annual_depreciation']:<20.2f} {record['accumulated_depreciation']:<25.2f} {record['book_value']:<15.2f}")

    except ValueError:
        print("Entrada no válida. El ID del activo debe ser un número.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")

def main_menu():
    """Displays the main menu and handles user input."""
    database_manager.initialize_database()

    while True:
        print("\nSistema de Gestión de Activos Fijos:")
        print("1. Agregar Nuevo Activo")
        print("2. Ver Inventario de Activos")
        print("3. Actualizar detalles del activo")
        print("4. Desactivar un activo")
        print("5. Calcular reporte anual de depreciación")
        print("6. Buscar Activo")
        print("7. Ver Historial de Depreciación de un Activo")
        print("8. Salir")

        choice = input("Ingrese su elección (1-8): ")

        if choice == '1':
            create_asset_flow()
        elif choice == '2':
            view_assets_flow()
        elif choice == '3':
            update_asset_flow()
        elif choice == '4':
            deactivate_asset_flow()
        elif choice == '5':
            calculate_depreciation_flow()
        elif choice == '6':
            search_asset_flow()
        elif choice == '7':
            view_asset_deprecation_history_flow()
        elif choice == '8':
            print("Saliendo de la aplicación.")
            break
        else:
            print("Elección no válida. Ingrese un número entre 1 y 8.")

if __name__ == '__main__':
    main_menu()
