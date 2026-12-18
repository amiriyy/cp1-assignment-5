import json
from math import ceil


def parse_line(line):
    parts = line.rstrip("\r\n").split(",")
    if len(parts) != 2:
        raise ValueError("expected 2 values")

    name = parts[0].strip()
    pages_str = parts[1].strip()

    if not pages_str.isdigit():
        raise ValueError("pages must be a whole number")

    pages = int(pages_str)
    if pages < 1 or pages > 300:
        raise ValueError("pages must be from 1 to 300")

    return (name, pages)


def packs_needed(pages):
    return ceil(pages / 100)


def load_totals(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


assert parse_line("Aziza,25\n") == ("Aziza", 25)
assert parse_line(" Bekzod , 120 ") == ("Bekzod", 120)
assert packs_needed(250) == 3
assert packs_needed(100) == 1
assert packs_needed(1) == 1
assert load_totals("no_such_file.json") == {}

totals = load_totals("totals.json")

lines = []
found = True
try:
    with open("today.csv", "r", encoding="utf-8") as file:
        file.readline()
        lines = file.readlines()
except FileNotFoundError:
    print("File today.csv not found")
    found = False

if found:
    accepted = 0
    rejected = 0
    today_pages = 0
    errors = []

    for line_num, line in enumerate(lines, start=2):
        if line.strip() == "":
            continue
        try:
            customer, pages = parse_line(line)
            totals[customer] = totals.get(customer, 0) + pages
            today_pages += pages
            accepted += 1
        except ValueError as error:
            rejected += 1
            errors.append(f"line {line_num}: {error}")

    with open("errors.txt", "w", encoding="utf-8") as file:
        for error_line in errors:
            file.write(error_line + "\n")

    with open("totals.json", "w", encoding="utf-8") as file:
        json.dump(totals, file, indent=2)

    with open("history.txt", "a", encoding="utf-8") as file:
        file.write(f"{accepted} accepted, {rejected} rejected, {today_pages} pages\n")

    print(f"Accepted orders: {accepted}")
    print(f"Rejected orders: {rejected}")
    print(f"Pages today: {today_pages}")
    print(f"Paper packs needed: {packs_needed(today_pages)}")

    if not totals:
        print("Totals: none")
    else:
        print("Totals:")
        for name, pages in totals.items():
            print(f"  {name}: {pages}")

        top_name = ""
        top_pages = -1
        for name, pages in totals.items():
            if pages > top_pages:
                top_name = name
                top_pages = pages
        print(f"Top customer: {top_name} ({top_pages} pages)")
