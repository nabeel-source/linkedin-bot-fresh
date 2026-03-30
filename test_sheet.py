from sheet_utils import get_sheet, get_rows

sheet = get_sheet()
rows = get_rows(sheet)

print("Connected successfully")
print("Number of rows found:", len(rows))

if rows:
    print("First row:")
    print(rows[0])