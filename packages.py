import re
from datetime import datetime

from hash_table import HashTable
from helper import read_data_from_file

# Initalize package hash table
package_hash_table = HashTable()

def load_package_data():
    packages = read_data_from_file('./data/packages.csv')
    for package in packages:
        insert_package(package)

# Data will have 8 columns defined in the packages.csv file
# Note: Also need to include other properties to update and use later
def insert_package(data):
   
    package_id = int(data[0]) # Package ID is first key
    package_address = data[1]
    package_city = data[2]
    package_state = data[3]
    package_zip = data[4]
    package_deadline = data[5]
    package_weight = data[6]
    package_notes = data[7]

    package_hash_table.insert(package_id,  {
        'id': package_id, 
        'address': package_address, 
        'city': package_city,
        'state': package_state,
        'zip': package_zip,
        'deadline': package_deadline,
        'weight': package_weight,
        'notes': package_notes,

        # Note specific properties
        "must_be_on_truck": None,
        "available_time": '',
        "group": '',

        "delivered_at": None,
        'status': 'HUB'
    })

def get_package(id):
    return package_hash_table.get(id)

def parse_special_rules(package):
    # Only applies to package 9 due to unique rule
    if package["id"] == 9:
        package["available_time"] = datetime.strptime("10:20 AM", "%I:%M %p")
        package["address"] = "410 S State St"  # corrected per project spec
        return
    
    notes = package["notes"].lower()

    # 1. Must be on specific truck
    match = re.search(r"truck\s*(\d+)", notes)
    package["must_be_on_truck"] = int(match.group(1)) if match else None

    # 2. Delayed packages
    if "delayed" in notes or "will not arrive" in notes:
        package["available_time"] = datetime.strptime("09:05 AM", "%I:%M %p")
        package["status"] = "DELAYED"
    else:
        package["available_time"] = datetime.strptime("08:00 AM", "%I:%M %p")

    # 3. Group deliveries: "must be delivered with 13, 19"
    if "must be delivered with" in notes:
        group_ids = re.findall(r"\d+", notes)
        group = {int(x) for x in group_ids}
        group.add(package["id"])
        package["group"] = group
    else:
        package["group"] = {package["id"]}

def unify_groups(packages):
    # First gather all group sets
    group_map = []

    for pkg in packages:
        group = pkg["group"]
        if len(group) <= 1:
            continue
        group_map.append(group)

    # Merge overlapping groups
    merged = []
    while group_map:
        first = group_map.pop(0)
        changed = True
        while changed:
            changed = False
            for g in group_map[:]:
                if first & g:  # overlap?
                    first |= g
                    group_map.remove(g)
                    changed = True
        merged.append(first)

    # Assign unified groups back to packages
    for g in merged:
        for pid in g:
            packages.get(pid)["group"] = g  # Using get method for accessing package data

    return merged  # the list of actual groups

load_package_data()