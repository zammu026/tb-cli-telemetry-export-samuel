import os

def write_xlsx_from_long(long_csv_path: str, xlsx_path: str):
    # Conversión a XLSX desde CSV long (usa pandas + openpyxl)
    import pandas as pd
    os.makedirs(os.path.dirname(xlsx_path), exist_ok=True)
    df = pd.read_csv(long_csv_path)
    # Para evitar hojas enormes con pivot, se deja en formato long
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="telemetry")
