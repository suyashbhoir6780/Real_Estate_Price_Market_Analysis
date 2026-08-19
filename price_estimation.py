import pandas as pd
import numpy as np

MIN_COMPARABLES = 5  # minimum number of similar properties we prefer to use


def _median_price_estimate(subset, area):
   
    valid_prices = subset["Price_per_sqft"].dropna()

    if valid_prices.empty or area <= 0:
        return None

    median_price_per_sqft = valid_prices.median()
    estimated_price_lakh = (median_price_per_sqft * area) / 100000

    return estimated_price_lakh, median_price_per_sqft, len(valid_prices)


def estimate_price(df, city, locality, property_type, bhk, area,
                    min_comparables=MIN_COMPARABLES):
   
    if df is None or df.empty:
        return {
            "success": False,
            "message": "No data available for estimation.",
        }

    if area is None or area <= 0:
        return {
            "success": False,
            "message": "Please enter a valid area greater than 0 sq.ft.",
        }

    # Each fallback level: (description, filter mask)
    levels = [
        (
            "City + Locality + Property Type + BHK",
            (df["City"] == city) & (df["Locality"] == locality) &
            (df["Property_Type"] == property_type) & (df["BHK"] == bhk)
        ),
        (
            "City + Locality + BHK",
            (df["City"] == city) & (df["Locality"] == locality) &
            (df["BHK"] == bhk)
        ),
        (
            "City + Locality",
            (df["City"] == city) & (df["Locality"] == locality)
        ),
        (
            "City",
            (df["City"] == city)
        ),
        (
            "Entire Dataset",
            pd.Series(True, index=df.index)
        ),
    ]

    best_result = None
    best_level = None

    for level_name, mask in levels:
        subset = df[mask]
        result = _median_price_estimate(subset, area)

        if result is None:
            continue

        estimated_price_lakh, price_per_sqft, num_comparables = result

        # Keep the first level that meets the minimum comparable requirement
        if num_comparables >= min_comparables:
            best_result = result
            best_level = level_name
            break

        # Otherwise, remember it as a fallback in case nothing better is found
        if best_result is None:
            best_result = result
            best_level = level_name

    if best_result is None:
        return {
            "success": False,
            "message": "Not enough historical data to generate an estimate.",
        }

    estimated_price_lakh, price_per_sqft, num_comparables = best_result

    return {
        "success": True,
        "estimated_price_lakh": round(estimated_price_lakh, 2),
        "estimated_price_per_sqft": round(price_per_sqft, 2),
        "num_comparables": num_comparables,
        "comparison_level": best_level,
        "message": (
            f"Estimate based on {num_comparables} comparable propert"
            f"{'y' if num_comparables == 1 else 'ies'} "
            f"using comparison level: {best_level}."
        ),
    }
