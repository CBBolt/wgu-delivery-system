from datetime import datetime, timedelta

from hash_table import HashTable
from distances import distance_hash_table
from packages import package_hash_table, parse_special_rules, unify_groups
from helper import fmt_time

# --- Truck Constants ---
TRUCK_PACKAGE_LIMIT = 16
TRUCK_SPEED = 18  # MPH 

START_TIME = datetime.strptime("08:00", "%H:%M")

# ---------------------------

# --- Initialize data ---
distances = distance_hash_table

packages = package_hash_table

trucks = HashTable()
trucks.insert(1, {
    "id": 1,
    "packages": [],
    "depart_time": START_TIME,
    "distance_traveled": 0.0, 
    "current_location": "4001 South 700 East", 
    "current_time": START_TIME,
    "driver": None
})
trucks.insert(2, {
    "id": 2,
    "packages": [],
    "depart_time": datetime.strptime('09:05', "%H:%M"),
    "distance_traveled": 0.0, 
    "current_location": "4001 South 700 East", 
    "current_time": START_TIME,
    "driver": None
})
trucks.insert(3, {
    "id": 3,
    "packages": [],
    "depart_time": datetime.strptime('10:20', "%H:%M"),
    "distance_traveled": 0.0, 
    "current_location": "4001 South 700 East", 
    "current_time": START_TIME,
    "driver": None
})

drivers = HashTable()
drivers.insert(1, { 
    "id": 1,
    "current_truck": None,
    "current_location": "4001 South 700 East",
    "current_time": START_TIME
})
drivers.insert(2, { 
    "id": 2,
    "current_truck": None,
    "current_location": "4001 South 700 East",
    "current_time": START_TIME
})

# ---------------------

# --- Greedy Nearest Neighbor Algorithm ---

def nearest_neighbor_route(truck_id):
    truck = trucks.get(truck_id)
    hub = "4001 South 700 East"

    remaining = truck["packages"][:]  # copy
    route = []
    current_location = hub

    # Separate deadline vs non-deadline packages
    deadline_pkgs = [p for p in remaining if p["deadline"] and p["deadline"] != "EOD"]
    no_deadline_pkgs = [p for p in remaining if not p["deadline"] or p["deadline"] == "EOD"]

    # Sort deadline packages by actual deadline (earliest → latest)
    deadline_pkgs.sort(key=lambda p: p["deadline"])

    # MAIN LOOP
    while deadline_pkgs or no_deadline_pkgs:

        # Always service DEADLINE packages first
        if deadline_pkgs:
            candidates = deadline_pkgs
        else:
            candidates = no_deadline_pkgs

        # Pick the closest among this priority group
        closest_pkg = min(
            candidates,
            key=lambda p: distances.get(current_location).get(p["address"])
        )

        route.append(closest_pkg)
        current_location = closest_pkg["address"]

        # Remove from correct list
        if closest_pkg in deadline_pkgs:
            deadline_pkgs.remove(closest_pkg)
        else:
            no_deadline_pkgs.remove(closest_pkg)

    return route

# -------------------------------------

# --- Driver functions ---

def assign_driver_to_truck(driver_id, truck_id, print_logs=True):
    driver = drivers.get(driver_id)
    truck = trucks.get(truck_id)

    hub = "4001 South 700 East"

    # If driver is not at HUB, wait until they arrive
    if driver["current_location"] != hub:
        if print_logs:
            print(
                f"\n ** Driver {driver_id} is returning to HUB from Truck {driver['current_truck']} before taking Truck {truck_id} **"
            )
        return_driver_to_hub(driver_id)

    # Assign driver
    driver["current_truck"] = truck_id
    driver["current_time"] = max(driver["current_time"], truck["current_time"])
    truck["driver"] = driver_id

def return_driver_to_hub(driver_id):
    driver = drivers.get(driver_id)
    truck_id = driver["current_truck"]

    if truck_id is None:
        return  # driver is idle

    truck = trucks.get(truck_id)
    hub = "4001 South 700 East"

    if truck["current_location"] != hub:
        dist = distances.get(truck["current_location"]).get(hub)
        travel_time = timedelta(hours=dist / TRUCK_SPEED)

        # Move truck + driver
        truck["current_time"] += travel_time
        truck["distance_traveled"] += dist
        truck["current_location"] = hub

        driver["current_time"] = truck["current_time"]
        driver["current_location"] = hub

    # Truck returned — driver is now free
    driver["current_truck"] = None
    truck["driver"] = None

# --- Truck loading functions ---

def load_truck(id, packages):
    truck = trucks.get(id)
    truck["packages"].extend(packages)

    trucks.insert(id, truck)

def build_truck_assignments():
    # ---- Prepare ----
     # Sort the packages first by deadline
    def parse_available_time(pkg):
        available_time = pkg.get("available_time")
        if available_time != datetime.strptime("08:00 AM", "%I:%M %p"):
            return available_time
        else:
            return datetime.max
    
    pkg_list = sorted(packages, key=parse_available_time)

    # unify groups first
    groups = unify_groups(packages)

    # final bucket mapping: { pkg_id: bucket_number }
    bucket = HashTable()

    # For time comparisons
    t905 = datetime.strptime("09:05 AM", "%I:%M %p")
    t1030 = datetime.strptime("10:30 AM", "%I:%M %p")

    # -------------------------------
    # STEP 1 — Assign each package to a bucket
    # -------------------------------
    cycle_counter = 1  # Start with Truck 1

    for p in pkg_list:
        deadline = p["deadline"]
        avail = p["available_time"]

        if deadline != "EOD":
            dtime = datetime.strptime(deadline, "%I:%M %p")
        else:
            dtime = None

        # Assign buckets based on deadline or availability
        if dtime and dtime < t905:  # Early (<9 AM): must be bucket 1
            b = 1
        elif dtime and dtime <= t1030:  # Mid deadline (<= 10:30 AM) or late availability
            if avail >= t905:
                b = 2
            else:
                b = cycle_counter  # Assign to current truck (1 or 2)
                cycle_counter = 2 if cycle_counter == 1 else 1  # Toggle between 1 and 2
        elif avail >= t1030 or deadline == "EOD":  # EOD or availability >= 10:30 AM
            b = 3
        else:
            b = 1  # Default bucket 1 for any other case

        bucket.insert(p["id"], b)

    # -------------------------------
    # STEP 2 — Apply forced-truck override
    # -------------------------------
    for p in pkg_list:
        if p["must_be_on_truck"]:
            bucket.insert(p["id"], p["must_be_on_truck"])

    # -------------------------------
    # STEP 3 — Apply group override
    # -------------------------------
    for group in groups:
        group_bucket = min(bucket.get(pid) for pid in group)
        for pid in group:
            bucket.insert(pid, group_bucket)

    # -------------------------------
    # STEP 4 — Build truck loads
    # -------------------------------
    trucks_packages = HashTable()
    trucks_packages.insert(1, [])
    trucks_packages.insert(2, [])
    trucks_packages.insert(3, [])

    # Primary assignment
    for p in pkg_list:
        truck = bucket.get(p["id"])  # Get the bucket number for the package ID
        trucks_packages.get(truck).append(p)

    # -------------------------------
    # STEP 5 — Handle capacity overflow
    # -------------------------------
    def overflow(trucks_packages):
        """
        Move packages across trucks if any truck exceeds the package limit.
        """
        truck_ids = [1, 2, 3]  # List of truck numbers

        for i in range(len(truck_ids)):
            from_truck = truck_ids[i]
            to_truck = truck_ids[(i + 1) % len(truck_ids)]  # Circular: Truck 3 -> Truck 1

            while len(trucks_packages.get(from_truck)) > TRUCK_PACKAGE_LIMIT:
                pkg = trucks_packages.get(from_truck).pop()  # Move package from current truck
                trucks_packages.get(to_truck).insert(0, pkg) 

    # Apply overflow logic to prevent overloading
    overflow(trucks_packages)

    return trucks_packages


def parse_all_special_rules():
    for pkg_id in packages:
        parse_special_rules(pkg_id)

def inital_truck_load():
    # Step 1: parse all special notes
    parse_all_special_rules()
    
    # Step 2: build packages → truck assignments
    assignments = build_truck_assignments()

    for truck_id in range(1, len(list(assignments)) + 1):
        pkg_list = assignments.get(truck_id)  # Get the package list for each truck_id
        for pkg in pkg_list:
            load_truck(truck_id, [pkg])

# --- Main simulation --- 

def reset_simulation():
    global trucks, drivers, packages

    # Reset trucks
    for truck in trucks:
        truck["packages"] = []
        truck["distance_traveled"] = 0.0
        truck["current_location"] = "4001 South 700 East"
        truck["current_time"] = START_TIME
        truck["driver"] = None

    # Reset drivers
    for driver in drivers:
        driver["current_truck"] = None
        driver["current_location"] = "4001 South 700 East"
        driver["current_time"] = START_TIME

    # Reset packages
    for pkg in packages:
        pkg["delivered_at"] = None
        pkg["status"] = None

# Running the truck simulation
def truck_procedure(id, query_time=None, print_log=True):
    truck = trucks.get(id)

    if truck["driver"] is None:
        raise Exception(f"Truck {id} cannot move without a driver!")

    # Initialize truck driver and update current time of truck
    driver = drivers.get(truck["driver"])
    truck["current_time"] = driver["current_time"]

    # Ensure the truck doesn't leave early
    depart_time = truck["depart_time"]
    if driver["current_time"] < depart_time:
        driver["current_time"] = depart_time  
        truck["current_time"] = depart_time

    if query_time is None and print_log:
        print(f"\n=== TRUCK {id} STARTING AT {fmt_time(driver['current_time'])} ===")

    ordered_packages = nearest_neighbor_route(id)

    for package in ordered_packages:
        next_destination = package["address"]
        truck_location = truck["current_location"]

        # Calculate distance and time to next stop
        distance = distances.get(truck_location).get(next_destination)

        travel_hours = distance / TRUCK_SPEED
        travel_time = timedelta(hours=travel_hours)

        depart_time = truck["current_time"]
        arrival_time = depart_time + travel_time

        # If query_time is set, stop the simulation if we reach or exceed it
        if query_time and arrival_time > query_time:
            break
        
        if query_time is None and print_log:
            print(
                f"\nDepart: {fmt_time(depart_time)} | {truck_location}"
                f"\nArrive: {fmt_time(arrival_time)} | {next_destination}"
                f"\nDistance: {distance:.2f} miles"
                f"\nDelivered package {package['id']}"
            )

        # Update truck state
        truck["current_time"] = arrival_time
        truck["current_location"] = next_destination
        truck["distance_traveled"] += distance

        # Update driver
        driver["current_time"] = arrival_time
        driver["current_location"] = next_destination

        # Update package
        package["status"] = "DELIVERED"
        package["delivered_at"] = arrival_time

# ------------------------------------------

def main_truck_simulation(query_time=None, print_logs=True):
    reset_simulation()
    
    inital_truck_load()

    # Assign trucks 1 and 2 first
    assign_driver_to_truck(1, 1, print_logs)
    truck_procedure(1, query_time, print_logs)

    assign_driver_to_truck(2, 2, print_logs)
    truck_procedure(2, query_time, print_logs)

    # Now Truck 3 can leave once a driver is available
    # Driver 1 returns and takes Truck 3
    assign_driver_to_truck(1, 3, print_logs)
    truck_procedure(3, query_time, print_logs)   

    if query_time is None and print_logs:
        print("\n--- SUMMARY ---")
        total_miles_report()


# ----------------------------------------------------------

# --- Reporting functions --- 

'''
The below functions handling showing the status of the total miles per truck and 
per package statuses at certain times.
'''

def package_status_at_time(query_time):
    print(f"\n=== Package statuses at {fmt_time(query_time)} ===")
    print(f"\n{'ID':<4} {'Status':<12} {'Truck':<6} {'Last Location':<40} {'Available Time':<20} {'Deadline':<20} {'Delivered At':<20}")
    print("-" * 120)

    sorted_packages = sorted(map(lambda p: p["id"], package_hash_table))

    for pkg_id in sorted_packages:
        pkg = package_hash_table.get(pkg_id)

        delivered_at = pkg.get("delivered_at")
        status = pkg.get("status")
        truck_id = None
        last_location = "HUB"

        pkg_available_time = fmt_time(pkg.get("available_time"))
        display_available_time = pkg_available_time if pkg_available_time != "08:00 AM" else '-'
        display_delivered_time = fmt_time(delivered_at) if delivered_at is not None else '-'

        # Find truck & driver if package is en route or delivered
        for truck in trucks:
            if pkg in truck["packages"]:
                truck_id = truck["id"]
                last_location = truck["current_location"]
                break
        
        if delivered_at is not None and delivered_at <= query_time:
            status = "DELIVERED"
            last_location = pkg.get("address")
        elif query_time < pkg.get("available_time"):
            status = "DELAYED"
        elif last_location == "4001 South 700 East" and truck["depart_time"] >= query_time:
            status = "AT HUB"
        else:
            status = "EN ROUTE"


        print(f"{pkg_id:<4} {status:<12} {str(truck_id) if truck_id else '-':<6} "
              f"{last_location:<40} {display_available_time:<20} {pkg.get('deadline'):<20} {display_delivered_time:<20}")

def total_miles_report():
    total = sum(truck["distance_traveled"] for truck in trucks)
    print(f"\nTotal miles traveled by all trucks: {total:.2f}")
    for truck in trucks:
        print(f"Truck {truck["id"]}: {truck['distance_traveled']:.2f} miles")

# ------------------------------------------