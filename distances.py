import csv

from hash_table import HashTable

# Initialize distance hash table
distance_hash_table = HashTable()

def load_distance_data():
    with open('./data/distances.csv', newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)

    # Row 0 contains the column labels (addresses)
    headers = rows[0][1:]  # skip the first column (row labels)

    # For each row after the header
    for r in range(1, len(rows)):
        row_name = rows[r][0].strip()
        distance_hash_table.insert(row_name, {})
        
        # Extract row distances
        row_values = rows[r][1:]

        for c, dist in enumerate(row_values):
            col_name = headers[c].strip()

            # Skip empty cells just in case
            if dist.strip() == "":
                continue

            distance = float(dist)

             # Set distance for the row to column name
            distance_hash_table.get(row_name)[col_name] = distance

            # Ensure the column exists in the table; if not, insert an empty dictionary
            if col_name not in distance_hash_table:
                distance_hash_table.insert(col_name, {})

            # Set distance for the column to row name (for bidirectional lookup)
            distance_hash_table.get(col_name)[row_name] = distance

# Load the CSV into the distance hash table
load_distance_data()