def extract_procurement_data(row):
    return {
        "id": row.get("identifier"),
        "title": row.get("title"),
        "start_date": row.get("temporal_start")
    }
