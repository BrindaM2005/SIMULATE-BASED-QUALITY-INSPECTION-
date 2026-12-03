from database import initialize_database, get_all_inspections

initialize_database()

records = get_all_inspections()

print("Saved inspection records:", len(records))

for record in records:
    print(record)