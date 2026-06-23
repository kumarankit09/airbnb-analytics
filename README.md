## Overview
End-to-end data engineering and analytics project analyzing 28,806+ Bangkok 
Airbnb listings. This project demonstrates ETL pipeline development, SQL-driven 
market analysis, and interactive dashboard creation.
 
## Project Components
 
### 1. ETL Pipeline (`pipeline.py`)
- **Extract**: Load Bangkok Airbnb data from CSV
- **Transform**: Clean prices, handle missing values, feature engineering
- **Load**: Store processed data in SQLite database
- **Analysis**: SQL queries for market segmentation and insights
- **Visualization**: Generate matplotlib charts
### 2. Interactive Dashboard (`app.py`)
- Built with Streamlit for real-time exploration
- 5 interactive tabs analyzing different aspects
- Dynamic filters by price range, room type, neighborhoods
- Live KPI metrics and visualizations
- Professional Navy/Teal color scheme
### 3. Data
- Original: 28,806 listings, 75+ columns
- Processed: 21,073 clean listings after outlier removal
- Databases: SQLite (`airbnb.db`)
## Tech Stack
- **Languages**: Python 3.8+
- **Data Processing**: Pandas, NumPy
- **Database**: SQLite, SQLAlchemy
- **Visualization**: Matplotlib, Seaborn
- **Dashboard**: Streamlit
- **Version Control**: Git & GitHub
## Key Insights
- Market segmentation across 5 price tiers (Budget to Luxury)
- 50+ neighborhoods analyzed by average price and guest ratings
- Identified undervalued listings trading 15-20% below segment average
- Interactive visualizations enabling real-time market exploration
## Installation & Setup
 
### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
### Steps
 
1. Clone this repository
```bash
   git clone https://github.com/YOUR_USERNAME/airbnb-analytics.git
   cd airbnb-analytics
```
 
2. Create virtual environment
```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   venv\Scripts\activate     # Windows
```
 
3. Install dependencies
```bash
   pip install -r requirements.txt
```
 
4. Run ETL pipeline
```bash
   python pipeline.py
```
 
5. Launch dashboard
```bash
   streamlit run app.py
```
 
6. Open browser to http://localhost:8501
## Project Structure
```
airbnb-analytics/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── pipeline.py              # ETL pipeline script
├── app.py                   # Streamlit dashboard
├── airbnb.db               # SQLite database (generated)
├── data/
│   └── listings.csv         # Raw data
└── outputs/
    └── airbnb_dashboard.png # Generated visualizations
```
 
## Usage
 
### Analyzing Data with Dashboard
1. Run `streamlit run app.py`
2. Use filters to explore:
   - Price distribution across Bangkok
   - Neighborhood pricing analysis
   - Room type comparisons
   - Best value listings
   - Market composition
### Custom SQL Queries
Edit `analysis.sql` to run custom queries on `airbnb.db`
 
## Results & Insights
- **Market Size**: 21,073 listings after cleaning
- **Price Range**: ฿50 - ฿10,000 per night
- **Average Rating**: 4.6/5.0 ⭐
- **Top Neighborhoods**: Pathum Wan, Sathorn, Bang Rak (highest average prices)
## Technologies Learned
✓ ETL pipeline design and implementation
✓ SQL data analysis and aggregation
✓ Python data manipulation (Pandas, NumPy)
✓ Interactive dashboard development (Streamlit)
✓ Data visualization (Matplotlib, Seaborn)
✓ Database design and optimization
✓ Git version control and GitHub collaboration
 
## Future Improvements
- [ ] Add predictive pricing model (Linear Regression / Random Forest)
- [ ] Implement time-series analysis if date data available
- [ ] Create neighborhood recommendation engine
- [ ] Deploy dashboard to Streamlit Cloud for public access
- [ ] Add PDF report generation for stakeholders
## Author
**Kumar Ankit**
- Email: kumar.ankit982000@gmail.com
- LinkedIn: [linkedin.com/in/k-ankit01](https://www.linkedin.com/in/k-ankit01/)
- Portfolio: [github.com/YOUR_USERNAME](https://github.com/YOUR_USERNAME)
## License
MIT License - feel free to use this project for learning purposes
 
## Acknowledgments
- Data source: Inside Airbnb (Bangkok, Thailand)
- Built as part of data engineering portfolio development
────────────────────────────────────────────────────────────────────────────
