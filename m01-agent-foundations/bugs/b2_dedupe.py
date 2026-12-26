"""BUG 2. Sales says: 'Asha from Northwind got two reps calling her on the same day.'"""


def find_duplicates(leads):
    """Return {lead_id: id_of_the_earlier_lead_it_duplicates}."""
    seen, dupes = {}, {}
    for lead in leads:
        key = lead["email"].lower()
        if key in seen:
            dupes[lead["id"]] = seen[key]
        else:
            seen[key] = lead["id"]
    return dupes
