import pandas as pd
import numpy as np


def load_dataset(file_path):
   
    try:
        df = pd.read_excel(file_path)
        return df
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return None
    except Exception as e:
        print(f"Error while loading the dataset: {e}")
        return None


def inspect_dataset(df):
    
    if df is None or df.empty:
        return {"error": "Dataset is empty or could not be loaded."}

    info = {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
    }
    return info


def handle_missing_values(df):
    
    df = df.copy()

    numeric_columns = [
        "BHK", "Area_sqft", "Bathrooms", "Balcony", "Floor",
        "Total_Floors", "Property_Age_Years", "Latitude", "Longitude"
    ]

    for col in numeric_columns:
        if col in df.columns:
            median_value = df[col].median()
            df[col] = df[col].fillna(median_value)

    categorical_fill_values = {
        "Locality": "Not Specified",
        "Furnishing": "Not Specified",
        "Parking": "No Parking",
        "Amenities": "Not Specified",
    }

    for col, fill_value in categorical_fill_values.items():
        if col in df.columns:
            df[col] = df[col].fillna(fill_value)

    return df


def remove_duplicates(df):
    
    df = df.copy()

    df = df.drop_duplicates()

    if "Property_ID" in df.columns:
        df = df.drop_duplicates(subset="Property_ID", keep="first")

    return df

def correct_data_types(df):
    
    df = df.copy()

    if "Listing_Date" in df.columns:
        df["Listing_Date"] = pd.to_datetime(df["Listing_Date"], errors="coerce")

    whole_number_columns = ["BHK", "Bathrooms", "Balcony", "Floor", "Total_Floors"]
    for col in whole_number_columns:
        if col in df.columns:
            df[col] = df[col].round(0).astype("Int64")

    text_columns = df.select_dtypes(include="object").columns
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()

    return df

def calculate_price_per_sqft(df):
    
    df = df.copy()

    if "Price_per_sqft" not in df.columns:
        df["Price_per_sqft"] = np.nan

    if "Total_Price_Lakh" in df.columns and "Area_sqft" in df.columns:
        safe_area = df["Area_sqft"].replace(0, np.nan)
        calculated = (df["Total_Price_Lakh"] * 100000) / safe_area

        missing_mask = df["Price_per_sqft"].isnull()
        df.loc[missing_mask, "Price_per_sqft"] = calculated[missing_mask]

    return df

def clean_data(df):
   
    if df is None or df.empty:
        return df

    df = remove_duplicates(df)
    df = handle_missing_values(df)
    df = correct_data_types(df)
    df = calculate_price_per_sqft(df)

    return df


def load_and_clean_data(file_path):
   
    df = load_dataset(file_path)
    if df is None:
        return None
    return clean_data(df)
