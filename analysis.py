import pandas as pd
import numpy as np

def get_basic_stats(df):

    stats = {
        "total_properties": len(df),
        "num_cities": df["City"].nunique() if "City" in df.columns else 0,
        "num_localities": df["Locality"].nunique() if "Locality" in df.columns else 0,
        "avg_price": df["Total_Price_Lakh"].mean(),
        "median_price": df["Total_Price_Lakh"].median(),
        "min_price": df["Total_Price_Lakh"].min(),
        "max_price": df["Total_Price_Lakh"].max(),
        "avg_price_per_sqft": df["Price_per_sqft"].mean(),
    }
    return stats



def city_analysis(df):
    """
    Returns a DataFrame with one row per city containing:
    property count, average price, median price, and average price/sq.ft.
    """
    summary = df.groupby("City").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
        Median_Price_Lakh=("Total_Price_Lakh", "median"),
        Avg_Price_per_sqft=("Price_per_sqft", "mean"),
    ).reset_index()

    summary = summary.sort_values(by="Avg_Price_Lakh", ascending=False)
    return summary


def top_expensive_cities(city_df, n=5):
    return city_df.sort_values(by="Avg_Price_Lakh", ascending=False).head(n)


def top_affordable_cities(city_df, n=5):
    return city_df.sort_values(by="Avg_Price_Lakh", ascending=True).head(n)


def locality_analysis(df, city=None):

    data = df if city is None else df[df["City"] == city]

    summary = data.groupby("Locality").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
        Avg_Price_per_sqft=("Price_per_sqft", "mean"),
    ).reset_index()

    summary = summary.sort_values(by="Avg_Price_Lakh", ascending=False)
    return summary


def top_expensive_localities(locality_df, n=10):
    return locality_df.sort_values(by="Avg_Price_Lakh", ascending=False).head(n)


def top_affordable_localities(locality_df, n=10):
    return locality_df.sort_values(by="Avg_Price_Lakh", ascending=True).head(n)


def bhk_analysis(df):
    
    summary = df.groupby("BHK").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
        Avg_Area_sqft=("Area_sqft", "mean"),
        Avg_Price_per_sqft=("Price_per_sqft", "mean"),
    ).reset_index()

    summary = summary.sort_values(by="BHK")
    return summary

def property_type_analysis(df):
   
    summary = df.groupby("Property_Type").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
        Avg_Price_per_sqft=("Price_per_sqft", "mean"),
    ).reset_index()

    summary = summary.sort_values(by="Avg_Price_Lakh", ascending=False)
    return summary


def furnishing_vs_price(df):
    if "Furnishing" not in df.columns:
        return None
    return df.groupby("Furnishing").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
    ).reset_index()


def property_age_vs_price(df):
    if "Property_Age_Years" not in df.columns:
        return None
    # Group ages into simple bins so the relationship is easy to read
    bins = [-1, 5, 10, 20, 30, 100]
    labels = ["0-5 yrs", "6-10 yrs", "11-20 yrs", "21-30 yrs", "30+ yrs"]
    age_group = pd.cut(df["Property_Age_Years"], bins=bins, labels=labels)

    result = df.groupby(age_group, observed=True).agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
    ).reset_index()
    result = result.rename(columns={"Property_Age_Years": "Age_Group"})
    return result


def bathrooms_vs_price(df):
    if "Bathrooms" not in df.columns:
        return None
    return df.groupby("Bathrooms").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
    ).reset_index()


def parking_vs_price(df):
    if "Parking" not in df.columns:
        return None
    return df.groupby("Parking").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
    ).reset_index()


def transaction_type_vs_price(df):
    if "Transaction_Type" not in df.columns:
        return None
    return df.groupby("Transaction_Type").agg(
        Property_Count=("Property_ID", "count"),
        Avg_Price_Lakh=("Total_Price_Lakh", "mean"),
    ).reset_index()


def area_vs_price(df):
    """
    Returns the two raw columns needed for an Area vs Price scatter plot.
    """
    if "Area_sqft" not in df.columns or "Total_Price_Lakh" not in df.columns:
        return None
    return df[["Area_sqft", "Total_Price_Lakh"]].dropna()

def correlation_analysis(df):
    
    numeric_df = df.select_dtypes(include=np.number)
    correlation = numeric_df.corr()
    return correlation


def get_market_insights(df):
   
    insights = {}

    city_summary = city_analysis(df)
    if not city_summary.empty:
        insights["most_expensive_city"] = city_summary.iloc[0]["City"]
        insights["most_expensive_city_price"] = city_summary.iloc[0]["Avg_Price_Lakh"]

        cheapest_row = city_summary.sort_values("Avg_Price_Lakh").iloc[0]
        insights["most_affordable_city"] = cheapest_row["City"]
        insights["most_affordable_city_price"] = cheapest_row["Avg_Price_Lakh"]

    locality_summary = locality_analysis(df)
    if not locality_summary.empty:
        top_locality = locality_summary.sort_values(
            "Avg_Price_per_sqft", ascending=False
        ).iloc[0]
        insights["highest_price_per_sqft_locality"] = top_locality["Locality"]
        insights["highest_price_per_sqft_value"] = top_locality["Avg_Price_per_sqft"]

    if "BHK" in df.columns and not df["BHK"].dropna().empty:
        insights["most_common_bhk"] = df["BHK"].mode()[0]

    type_summary = property_type_analysis(df)
    if not type_summary.empty:
        insights["most_expensive_property_type"] = type_summary.iloc[0]["Property_Type"]

    insights["avg_price"] = df["Total_Price_Lakh"].mean()
    insights["avg_price_per_sqft"] = df["Price_per_sqft"].mean()

    return insights
