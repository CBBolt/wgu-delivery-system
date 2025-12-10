import csv

def fmt_time(dt):
    return dt.strftime("%I:%M %p")

def read_data_from_file(path):
    rows = []
    with open(path, newline="") as file:
        reader = csv.reader(file)
        next(reader, None)   # skip the first row (header)
        for row in reader:
            rows.append(row)
    return rows