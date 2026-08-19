# Real Estate Price & Market Analysis System

A Diploma Computer Engineering major project that analyzes Indian residential
real-estate data to identify pricing patterns, location trends, and property
characteristics, and provides a simple historical price estimate through an
interactive Streamlit dashboard.

## Description

This project loads a real-estate dataset, cleans it, and performs
exploratory data analysis on prices, cities, localities, BHK types, and
property types. Results are presented through an interactive Streamlit
web application with Matplotlib charts. A simple, non-machine-learning
price estimation tool is also included.

## Objectives

- Load and clean real-world style real-estate data
- Explore pricing patterns across cities, localities, BHK and property types
- Visualize trends using Matplotlib
- Generate dynamic, data-driven market insights
- Provide a historical price estimate for a user-described property

## Features

- **Home** — key dataset metrics at a glance
- **Market Overview** — city-wise property count, average price, and price/sq.ft.
- **Location Analysis** — drill down into any city's localities
- **Price Analysis** — price distribution, price/sq.ft. distribution, area vs price
- **Property Analysis** — BHK, property type, furnishing, bathrooms, parking,
  property age, and a correlation heatmap
- **Price Estimation** — historical median price/sq.ft. based estimate with
  a fallback strategy when specific matches are limited
- **About** — project details, limitations, and future scope

## Dataset

- File: `dataset/Real_Estate_Price_Market_Analysis.xlsx`
- 10,000 residential property records
- 20 Indian cities, 180+ localities
- Columns include City, Locality, Property_Type, BHK, Area_sqft, Bathrooms,
  Balcony, Floor, Total_Floors, Property_Age_Years, Furnishing, Parking,
  Amenities, Transaction_Type, Price_per_sqft, Total_Price_Lakh, Latitude,
  Longitude

The original Excel file is never modified by the application — it is read
into memory and cleaned in a copy of the data.

## Technologies

- Python 3
- Streamlit (web application framework)

## Libraries Used

- `pandas` — data loading, cleaning, and analysis
- `numpy` — numerical operations
- `matplotlib` — charts and visualizations
- `streamlit` — interactive web application

No machine learning libraries (e.g., scikit-learn) are used in this project.

## Folder Structure

```text
Real_Estate_Project/
│
├── app.py                 # Main Streamlit application
├── data_processing.py     # Data loading, cleaning, preprocessing
├── analysis.py             # Statistical and market analysis functions
├── price_estimation.py    # Historical (non-ML) price estimation logic
│
├── dataset/
│   └── Real_Estate_Price_Market_Analysis.xlsx
│
└── README.md
```

## Installation

1. Open the `Real_Estate_Project` folder in **Visual Studio Code**.
2. (Optional but recommended) Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   ```

3. Check your Python version (Python 3.9+ recommended):

   ```bash
   python --version
   ```

4. Install the required libraries:

   ```bash
   pip install pandas numpy matplotlib streamlit openpyxl
   ```

   (`openpyxl` is required by pandas to read `.xlsx` files.)

5. Make sure the dataset file is placed at:

   ```text
   Real_Estate_Project/dataset/Real_Estate_Price_Market_Analysis.xlsx
   ```

## How to Run

From inside the `Real_Estate_Project` folder, run:

```bash
python -m streamlit run app.py
```

Streamlit will open the application automatically in your default browser
(usually at `http://localhost:8501`).

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'streamlit'` | Run `pip install streamlit` |
| `FileNotFoundError` for the Excel file | Confirm the file is inside the `dataset/` folder with the exact name shown above |
| App shows "Could not load the dataset" | Check the file path and that the Excel file is not open in another program |
| Charts not appearing | Make sure `matplotlib` is installed and the app was restarted after installing |
| Port already in use | Run `streamlit run app.py --server.port 8502` |

## Screenshots

_(Add screenshots of the Home, Market Overview, and Price Estimation pages here.)_

## Limitations

- Price estimation is based on historical comparable properties, not
  real-time market data.
- Historical data does not guarantee future prices.
- The system does not perform real-time market tracking.
- The system does not provide investment advice.
- Results depend on the quality and coverage of the source dataset.

## Future Scope

- Real-time property listings
- Larger real-world datasets
- Machine learning based price prediction models
- Real-time market trend tracking
- Interactive maps
- Rental price analysis
- Mobile application
- Property recommendation system

---

This project uses statistical/historical price estimation and does **not**
use machine learning.
