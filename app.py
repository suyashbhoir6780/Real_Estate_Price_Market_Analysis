# first we import libraries

import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

import data_processing as dp
import analysis as an
import price_estimation as pe


DATA_PATH = "Real_Estate_Price_Market_Analysis.xlsx"

CHART_COLORS = {
    "blue": "#4C72B0",
    "orange": "#DD8452",
    "green": "#55A868",
    "red": "#C44E52",
    "purple": "#8172B2",
}

@st.cache_data
def get_cleaned_data():
    df = dp.load_and_clean_data(DATA_PATH)
    return df


def apply_custom_style():
    st.markdown("""
        <style>
        .main {
            padding-top: 1rem;
        }

        h1 {
            text-align: center;
        }
        </style>
    """, unsafe_allow_html=True)

def render_header():
    st.markdown("# 🏠 Real Estate Price & Market Analysis")
    st.markdown(
        "##### Indian Residential Property Market Analytics"
    )
    st.caption(
        "Explore pricing patterns across cities and localities, compare "
        "property types and BHK segments, and generate a historical price "
        "estimate — all from the sidebar filters and navigation."
    )
    st.divider()


def _style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


def bar_chart(labels, values, title, xlabel, ylabel,
              color=CHART_COLORS["blue"], rotate=45, figsize=(7, 4)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(labels.astype(str), values, color=color)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _style_axes(ax)
    plt.setp(ax.get_xticklabels(), rotation=rotate, ha="right")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def hist_chart(series, title, xlabel, ylabel="Number of Properties",
               color=CHART_COLORS["blue"], bins=40, figsize=(7, 4)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.hist(series.dropna(), bins=bins, color=color, edgecolor="white")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _style_axes(ax)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def scatter_chart(x, y, title, xlabel, ylabel,
                   color=CHART_COLORS["orange"], figsize=(7, 4)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(x, y, alpha=0.3, s=10, color=color)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _style_axes(ax)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def fmt_lakh(value):
    return f"₹{value:,.2f} L"


FILTER_KEYS = [
    "filter_city", "filter_locality", "filter_type", "filter_bhk",
    "filter_furnishing", "filter_transaction", "filter_parking",
    "filter_price", "filter_area",
]


def reset_filters():
    for key in FILTER_KEYS:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()


def build_sidebar_filters(df):
    
    st.sidebar.header("⚙️ Filters")

    with st.sidebar.expander("📍 Location", expanded=True):
        selected_cities = st.multiselect(
            "City", sorted(df["City"].unique()), key="filter_city"
        )
        locality_pool = df[df["City"].isin(selected_cities)] if selected_cities else df
        selected_localities = st.multiselect(
            "Locality", sorted(locality_pool["Locality"].unique()), key="filter_locality"
        )

    with st.sidebar.expander("🏠 Property", expanded=False):
        selected_types = st.multiselect(
            "Property Type", sorted(df["Property_Type"].unique()), key="filter_type"
        )
        bhk_options = sorted(df["BHK"].dropna().unique())
        selected_bhk = st.multiselect("BHK", bhk_options, key="filter_bhk")

    with st.sidebar.expander("🛋 Features", expanded=False):
        selected_furnishing = st.multiselect(
            "Furnishing", sorted(df["Furnishing"].unique()), key="filter_furnishing"
        )
        selected_transaction = st.multiselect(
            "Transaction Type", sorted(df["Transaction_Type"].unique()), key="filter_transaction"
        )
        selected_parking = st.multiselect(
            "Parking", sorted(df["Parking"].unique()), key="filter_parking"
        )

    with st.sidebar.expander("💰 Price (Lakh)", expanded=False):
        price_min = float(df["Total_Price_Lakh"].min())
        price_max = float(df["Total_Price_Lakh"].max())
        price_range = st.slider(
            "Price Range", min_value=price_min, max_value=price_max,
            value=(price_min, price_max), key="filter_price"
        )

    with st.sidebar.expander("📐 Area (sq.ft.)", expanded=False):
        area_min = float(df["Area_sqft"].min())
        area_max = float(df["Area_sqft"].max())
        area_range = st.slider(
            "Area Range", min_value=area_min, max_value=area_max,
            value=(area_min, area_max), key="filter_area"
        )

    st.sidebar.button("🔄 Reset Filters", on_click=reset_filters, use_container_width=True)

    # --- apply the filters (row selection only) ---
    filtered = df.copy()
    if selected_cities:
        filtered = filtered[filtered["City"].isin(selected_cities)]
    if selected_localities:
        filtered = filtered[filtered["Locality"].isin(selected_localities)]
    if selected_types:
        filtered = filtered[filtered["Property_Type"].isin(selected_types)]
    if selected_bhk:
        filtered = filtered[filtered["BHK"].isin(selected_bhk)]
    if selected_furnishing:
        filtered = filtered[filtered["Furnishing"].isin(selected_furnishing)]
    if selected_transaction:
        filtered = filtered[filtered["Transaction_Type"].isin(selected_transaction)]
    if selected_parking:
        filtered = filtered[filtered["Parking"].isin(selected_parking)]
    filtered = filtered[
        (filtered["Total_Price_Lakh"] >= price_range[0]) &
        (filtered["Total_Price_Lakh"] <= price_range[1])
    ]
    filtered = filtered[
        (filtered["Area_sqft"] >= area_range[0]) &
        (filtered["Area_sqft"] <= area_range[1])
    ]

    st.sidebar.divider()
    st.sidebar.caption(f"Showing **{len(filtered):,}** of **{len(df):,}** properties")

    return filtered


def show_empty_warning():
    st.warning(
        "⚠️ No properties found for the selected filters.\n\n"
        "Please change your selection in the sidebar."
    )


def show_home_page(df):
    st.markdown("## 🏠 Dashboard")

    if df.empty:
        show_empty_warning()
        return

    stats = an.get_basic_stats(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Properties", f"{stats['total_properties']:,}")
    col2.metric("Average Price", fmt_lakh(stats["avg_price"]))
    col3.metric("Median Price", fmt_lakh(stats["median_price"]))
    col4.metric("Average Price/sq.ft.", f"₹{stats['avg_price_per_sqft']:.0f}")

    col5, col6 = st.columns(2)
    col5.metric("Number of Cities", stats["num_cities"])
    col6.metric("Number of Localities", stats["num_localities"])

    st.info(
        "Use the **Filters** in the sidebar to narrow down the dataset, and "
        "the **navigation** above the filters to explore each type of analysis."
    )

    with st.expander("📋 View Property Data"):
        st.dataframe(df, hide_index=True, use_container_width=True)


def show_market_overview_page(df):
    st.markdown("## 📊 Market Analysis")

    if df.empty:
        show_empty_warning()
        return

    city_df = an.city_analysis(df)

    col1, col2 = st.columns(2)
    with col1:
        bar_chart(city_df["City"], city_df["Property_Count"],
                  "Number of Properties by City", "City", "Property Count")
    with col2:
        bar_chart(city_df["City"], city_df["Avg_Price_Lakh"],
                  "Average Price by City", "City", "Average Price (Lakh)",
                  color=CHART_COLORS["orange"])

    bar_chart(city_df["City"], city_df["Avg_Price_per_sqft"],
              "Average Price per sq.ft. by City", "City", "Price per sq.ft. (₹)",
              color=CHART_COLORS["green"], figsize=(14, 4))

    st.divider()
    col3, col4 = st.columns(2)
    with col3:
        st.markdown("**Most Expensive Cities**")
        st.dataframe(an.top_expensive_cities(city_df, 5), hide_index=True, use_container_width=True)
    with col4:
        st.markdown("**More Affordable Cities**")
        st.dataframe(an.top_affordable_cities(city_df, 5), hide_index=True, use_container_width=True)


def show_location_analysis_page(df):
    st.markdown("## 📍 Location Analysis")

    if df.empty:
        show_empty_warning()
        return

    st.caption("Reflects the sidebar filters. Pick one city below to focus on its localities.")
    cities = sorted(df["City"].unique())
    selected_city = st.selectbox("Focus City", cities)

    city_data = df[df["City"] == selected_city]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Properties", len(city_data))
    col2.metric("Average Price", fmt_lakh(city_data["Total_Price_Lakh"].mean()))
    col3.metric("Median Price", fmt_lakh(city_data["Total_Price_Lakh"].median()))
    col4.metric("Avg Price/sq.ft.", f"₹{city_data['Price_per_sqft'].mean():.0f}")

    st.divider()

    locality_df = an.locality_analysis(df, city=selected_city)

    if locality_df.empty:
        st.warning("No locality data available for this city with the current filters.")
        return

    col5, col6 = st.columns(2)
    with col5:
        st.markdown(f"**Top Localities in {selected_city}**")
        top_localities = an.top_expensive_localities(locality_df, 10)
        bar_chart(top_localities["Locality"], top_localities["Avg_Price_Lakh"],
                  f"Top 10 Expensive Localities", "Locality", "Average Price (Lakh)",
                  color=CHART_COLORS["red"])
        st.dataframe(top_localities, hide_index=True, use_container_width=True)

    with col6:
        st.markdown(f"**More Affordable Localities in {selected_city}**")
        affordable_localities = an.top_affordable_localities(locality_df, 10)
        bar_chart(affordable_localities["Locality"], affordable_localities["Avg_Price_Lakh"],
                  f"Top 10 Affordable Localities", "Locality", "Average Price (Lakh)",
                  color=CHART_COLORS["purple"])
        st.dataframe(affordable_localities, hide_index=True, use_container_width=True)


def show_price_analysis_page(df):
    st.markdown("## 💰 Price Analysis")

    if df.empty:
        show_empty_warning()
        return

    stats = an.get_basic_stats(df)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Average Price", fmt_lakh(stats["avg_price"]))
    col2.metric("Median Price", fmt_lakh(stats["median_price"]))
    col3.metric("Minimum Price", fmt_lakh(stats["min_price"]))
    col4.metric("Maximum Price", fmt_lakh(stats["max_price"]))

    st.divider()

    col5, col6 = st.columns(2)
    with col5:
        hist_chart(df["Total_Price_Lakh"], "Distribution of Property Prices",
                   "Price (Lakh)", color=CHART_COLORS["blue"])
    with col6:
        hist_chart(df["Price_per_sqft"], "Distribution of Price per sq.ft.",
                   "Price per sq.ft. (₹)", color=CHART_COLORS["green"])

    area_price = an.area_vs_price(df)
    if area_price is not None and not area_price.empty:
        scatter_chart(area_price["Area_sqft"], area_price["Total_Price_Lakh"],
                      "Area vs Price", "Area (sq.ft.)", "Price (Lakh)",
                      color=CHART_COLORS["orange"], figsize=(14, 4))


def show_property_analysis_page(df):
    st.markdown("## 🏢 Property Analysis")

    if df.empty:
        show_empty_warning()
        return

    st.markdown("#### BHK Analysis")
    bhk_df = an.bhk_analysis(df)
    col1, col2 = st.columns(2)
    with col1:
        bar_chart(bhk_df["BHK"], bhk_df["Property_Count"],
                  "Property Count by BHK", "BHK", "Count", rotate=0)
    with col2:
        bar_chart(bhk_df["BHK"], bhk_df["Avg_Price_Lakh"],
                  "Average Price by BHK", "BHK", "Average Price (Lakh)",
                  color=CHART_COLORS["orange"], rotate=0)

    st.divider()
    st.markdown("#### Property Type Analysis")
    type_df = an.property_type_analysis(df)
    col3, col4 = st.columns(2)
    with col3:
        bar_chart(type_df["Property_Type"], type_df["Property_Count"],
                  "Property Count by Type", "Property Type", "Count")
    with col4:
        bar_chart(type_df["Property_Type"], type_df["Avg_Price_Lakh"],
                  "Average Price by Property Type", "Property Type",
                  "Average Price (Lakh)", color=CHART_COLORS["green"])

    furnishing_df = an.furnishing_vs_price(df)
    bathrooms_df = an.bathrooms_vs_price(df)
    if furnishing_df is not None or bathrooms_df is not None:
        st.divider()
        st.markdown("#### Furnishing & Bathrooms")
        col5, col6 = st.columns(2)
        if furnishing_df is not None:
            with col5:
                bar_chart(furnishing_df["Furnishing"], furnishing_df["Avg_Price_Lakh"],
                          "Average Price by Furnishing Type", "Furnishing",
                          "Average Price (Lakh)", color=CHART_COLORS["purple"], rotate=0)
        if bathrooms_df is not None:
            with col6:
                bar_chart(bathrooms_df["Bathrooms"], bathrooms_df["Avg_Price_Lakh"],
                          "Average Price by Number of Bathrooms", "Bathrooms",
                          "Average Price (Lakh)", color=CHART_COLORS["red"], rotate=0)

    parking_df = an.parking_vs_price(df)
    age_df = an.property_age_vs_price(df)
    if parking_df is not None or age_df is not None:
        st.divider()
        st.markdown("#### Parking & Property Age")
        col7, col8 = st.columns(2)
        if parking_df is not None:
            with col7:
                bar_chart(parking_df["Parking"], parking_df["Avg_Price_Lakh"],
                          "Average Price by Parking Availability", "Parking",
                          "Average Price (Lakh)", color=CHART_COLORS["blue"], rotate=0)
        if age_df is not None:
            with col8:
                bar_chart(age_df["Age_Group"], age_df["Avg_Price_Lakh"],
                          "Average Price by Property Age", "Age Group",
                          "Average Price (Lakh)", color=CHART_COLORS["orange"], rotate=0)

    st.divider()
    st.markdown("#### Correlation Between Numeric Features")
    st.caption(
        "Correlation values range from -1 to 1. A value close to 1 means "
        "two values tend to increase together; close to -1 means one tends "
        "to increase as the other decreases. Correlation does not prove "
        "that one factor causes the other."
    )
    correlation = an.correlation_analysis(df)

    fig, ax = plt.subplots(figsize=(9, 7))
    im = ax.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(correlation.columns)))
    ax.set_yticks(range(len(correlation.columns)))
    ax.set_xticklabels(correlation.columns, rotation=45, ha="right")
    ax.set_yticklabels(correlation.columns)
    for i in range(len(correlation.columns)):
        for j in range(len(correlation.columns)):
            ax.text(j, i, f"{correlation.iloc[i, j]:.2f}",
                    ha="center", va="center", color="black", fontsize=7)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Correlation Heatmap", fontsize=11, fontweight="bold")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def show_price_estimation_page(df):
    
    st.markdown("## 🔮 Price Estimation")
    st.caption(
        "This tool always searches the complete historical dataset "
        "(independent of the sidebar filters) so it has the widest possible "
        "pool of comparable properties."
    )
    st.write(
        "This tool provides a **Historical Price Estimate** based on similar "
        "properties already present in the dataset. It uses simple statistics "
        "(median price per sq.ft.), NOT machine learning, and is not a "
        "guaranteed or future market price."
    )

    st.divider()

    col_in1, col_in2 = st.columns(2)
    with col_in1:
        cities = sorted(df["City"].unique())
        selected_city = st.selectbox("City", cities)

        localities = sorted(df[df["City"] == selected_city]["Locality"].unique())
        selected_locality = st.selectbox("Locality", localities)

    with col_in2:
        property_types = sorted(df["Property_Type"].unique())
        selected_type = st.selectbox("Property Type", property_types)

        bhk_options = sorted(df["BHK"].dropna().unique())
        selected_bhk = st.selectbox("BHK", bhk_options)

    area = st.number_input("Area (sq.ft.)", min_value=1.0, value=1000.0, step=50.0)

    if st.button("Estimate Price", use_container_width=True):
        result = pe.estimate_price(
            df,
            city=selected_city,
            locality=selected_locality,
            property_type=selected_type,
            bhk=selected_bhk,
            area=area,
        )

        st.divider()

        if not result.get("success"):
            st.error(result.get("message", "Could not generate an estimate."))
        else:
            st.success("Estimate generated successfully.")

            col1, col2 = st.columns(2)
            col1.metric("Estimated Price", fmt_lakh(result["estimated_price_lakh"]))
            col2.metric("Estimated Price/sq.ft.", f"₹{result['estimated_price_per_sqft']:.0f}")

            col3, col4 = st.columns(2)
            col3.metric("Comparable Properties Used", result["num_comparables"])
            col4.metric("Comparison Level", result["comparison_level"])

            st.info(result["message"])
            st.caption(
                "This is a Historical Price Estimate derived from past listings "
                "in the dataset. It is not an AI prediction, not a guarantee, "
                "and does not represent future market value."
            )


def show_about_page():
    st.markdown("## ℹ️ About This Project")

    col1, col2 = st.columns(2)
    with col1:
        with st.expander("Project Title & Objective", expanded=True):
            st.write("**Real Estate Price & Market Analysis System**")
            st.write(
                "To analyze Indian residential real-estate data and present "
                "pricing patterns, location trends, and property "
                "characteristics through an interactive dashboard, along "
                "with a simple historical price estimation tool."
            )

        with st.expander("Dataset", expanded=True):
            st.write(
                "10,000 residential property records across 20 Indian cities, "
                "including details such as city, locality, property type, BHK, "
                "area, price, and price per sq.ft."
            )

        with st.expander("Technologies & Libraries", expanded=True):
            st.write("Python, Pandas, NumPy, Matplotlib, Streamlit")

    with col2:
        with st.expander("Main Features", expanded=True):
            st.markdown(
                "- Data cleaning and preprocessing\n"
                "- City, locality, BHK and property-type analysis\n"
                "- Statistical price analysis and correlation analysis\n"
                "- Interactive Matplotlib visualizations\n"
                "- Historical (non-ML) price estimation with fallback logic"
            )

        with st.expander("Limitations", expanded=True):
            st.markdown(
                "- Historical data does not guarantee future prices\n"
                "- Price estimation depends on the availability of comparable properties\n"
                "- The system does not perform real-time market tracking\n"
                "- The system does not provide investment advice\n"
                "- Location accuracy depends on the quality of the source dataset"
            )

        with st.expander("Future Scope", expanded=True):
            st.markdown(
                "- Real-time property listings\n"
                "- Larger real-world datasets\n"
                "- Machine learning based price prediction\n"
                "- Interactive maps\n"
                "- Rental price analysis\n"
                "- Mobile application\n"
                "- Property recommendation system"
            )

    st.divider()
    st.info(
        "This project uses statistical/historical price estimation and "
        "does NOT use machine learning."
    )


def main():
    st.set_page_config(
        page_title="Real Estate Analytics Dashboard",
        page_icon="🏠",
        layout="wide",
    )
    apply_custom_style()

    df = get_cleaned_data()

    if df is None or df.empty:
        st.error(
            f"Could not load the dataset. Please make sure the file exists at: "
            f"'{DATA_PATH}'"
        )
        st.stop()

    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.radio(
        "Go to",
        [
            "🏠 Dashboard",
            "📊 Market Analysis",
            "📍 Location Analysis",
            "🏢 Property Analysis",
            "💰 Price Analysis",
            "🔮 Price Estimation",
            "ℹ️ About",
        ],
        label_visibility="collapsed",
    )
    st.sidebar.divider()

    filtered_df = build_sidebar_filters(df)

    render_header()

    try:
        if page == "🏠 Dashboard":
            show_home_page(filtered_df)
        elif page == "📊 Market Analysis":
            show_market_overview_page(filtered_df)
        elif page == "📍 Location Analysis":
            show_location_analysis_page(filtered_df)
        elif page == "🏢 Property Analysis":
            show_property_analysis_page(filtered_df)
        elif page == "💰 Price Analysis":
            show_price_analysis_page(filtered_df)
        elif page == "🔮 Price Estimation":
            show_price_estimation_page(df)
        elif page == "ℹ️ About":
            show_about_page()
    except Exception as e:
        st.error(f"Something went wrong while displaying this page: {e}")


if __name__ == "__main__":
    main()