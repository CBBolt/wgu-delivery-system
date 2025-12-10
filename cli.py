from datetime import datetime

from truck import main_truck_simulation, package_status_at_time, total_miles_report

# Define main command line interface window
def cli_menu():
    while True:
        print("\n--- WGUPS Delivery System ---")
        print("1: Run main simulation")
        print("2: Check package status at a time")
        print("3: Show total miles")
        print("4: Exit")
        choice = input("Choose an option: ")

        if choice == "1":
            main_truck_simulation()
        elif choice == "2":
            time_str = input("Enter time [24 Hour Format] (HH:MM): ")
            query_time = datetime.strptime(time_str, "%H:%M")
            main_truck_simulation(query_time, False)
            package_status_at_time(query_time)
        elif choice == "3":
            main_truck_simulation(None, False)
            total_miles_report()
        elif choice == "4":
            print("Exiting...")
            break
        else:
            print("Invalid choice")
