# ============================================================
# AIRBNB BANGKOK PRICE INTELLIGENCE PIPELINE
# A complete Data Engineering project: Extract → Transform → Load → Analyze → Visualize
# ============================================================

# Step 1: Import all the libraries we need
# Think of "import" like opening different apps before using them
import pandas as pd              # For handling data (like Excel but in Python)
import matplotlib.pyplot as plt  # For creating charts and graphs
import seaborn as sns            # Makes charts look prettier
from sqlalchemy import create_engine  # For connecting Python to a database
import warnings
warnings.filterwarnings('ignore')  # Hide annoying warning messages

print("✅ All libraries loaded successfully!")


# ============================================================
# STEP 1: EXTRACT — Read the raw data from the CSV file
# ============================================================
# "Extract" = Get the data from its original source (our CSV file)
# A CSV is just a spreadsheet saved as text (columns separated by commas)

def extract(file_path):
    """
    This function reads the CSV file and loads it into Python.
    
    Parameters:
        file_path: The path to our CSV file (e.g., 'data/listings.csv')
    
    Returns:
        df: A "dataframe" which is like a table in Python
            - Each row = one Airbnb listing
            - Each column = one detail about that listing (price, location, reviews, etc.)
    """
    print("\n📥 EXTRACTING data from CSV...")
    
    # pd.read_csv() reads the CSV file into a dataframe
    df = pd.read_csv(file_path)
    
    # Print how many listings we loaded
    print(f"   ✅ Loaded {len(df):,} listings from Bangkok")
    
    # Print the column names so we know what data we have
    print(f"   📊 Total columns available: {len(df.columns)}")
    print(f"   📊 Columns: {', '.join(df.columns[:10])}... (and {len(df.columns) - 10} more)")
    
    # Return the dataframe so the next function can use it
    return df


# ============================================================
# STEP 2: TRANSFORM — Clean and organize the data
# ============================================================
# "Transform" = Make raw messy data into clean, organized data
# Raw data is messy because:
#   - Prices have "$" and "," symbols (like "$1,595.00") — we need just numbers
#   - Some listings have missing data (empty cells)
#   - Some values are wrong (like a price of $0 or $1,000,000)
#   - We need to create NEW useful columns from existing data

def transform(df):
    """
    This function cleans and organizes the data.
    
    What we do:
    1. Keep only the columns we need (delete unnecessary ones)
    2. Clean the price column (remove $, comma, convert to numbers)
    3. Remove rows with missing critical data
    4. Remove unrealistic prices (too cheap or too expensive)
    5. Create NEW useful columns (features) from existing data
    
    Parameters:
        df: The raw dataframe from extract()
    
    Returns:
        df: The cleaned, organized dataframe
    """
    print("\n🔧 TRANSFORMING data...")
    
    # ===== 2.1: Select only the columns we care about =====
    # We have 79 columns but only need these important ones
    # Think of it like: we don't need all info about a person, just name, age, city
    columns_we_need = [
        'id',                          # Unique ID for the listing
        'name',                        # Name/title of the listing
        'host_name',                   # Who is hosting it
        'neighbourhood_cleansed',      # Area/neighborhood
        'room_type',                   # Entire home? Private room? etc.
        'accommodates',                # How many people it fits
        'bedrooms',                    # Number of bedrooms
        'bathrooms_text',              # Number of bathrooms
        'price',                       # Nightly price (needs cleaning!)
        'minimum_nights',              # Minimum nights to book
        'number_of_reviews',           # How many guest reviews
        'review_scores_rating',        # Average rating (like stars)
        'availability_365',            # Days available per year
        'estimated_revenue_l365d',     # Estimated yearly revenue
        'host_is_superhost',           # Is this host a "superhost"?
        'property_type',               # House? Apartment? Condo?
    ]
    
    # Keep only these columns, delete the rest
    df = df[columns_we_need]
    
    
    # ===== 2.2: Clean the PRICE column =====
    # Problem: Price looks like "$1,595.00" but we need just the number: 1595.0
    # Solution: Remove the "$" and "," symbols, then convert to a number
    
    if 'price' in df.columns:
        # Step A: Make sure price is text first (some might be numbers already)
        df['price'] = df['price'].astype(str)
        
        # Step B: Remove the "$" symbol
        # Example: "$1,595.00" → "1,595.00"
        df['price'] = df['price'].str.replace('$', '', regex=False)
        
        # Step C: Remove the "," symbol
        # Example: "1,595.00" → "1595.00"
        df['price'] = df['price'].str.replace(',', '', regex=False)
        
        # Step D: Convert to a number (float)
        # Example: "1595.00" → 1595.0
        # "errors='coerce'" means: if something can't become a number, make it NaN (empty)
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
    
    print(f"   ✅ Cleaned price column")
    
    
    # ===== 2.3: Remove rows with missing CRITICAL data =====
    # Some listings don't have a price — we can't analyze those
    # So we remove rows where price is empty/NaN
    
    initial_rows = len(df)
    df = df.dropna(subset=['price'])  # Remove rows where price is empty
    removed_no_price = initial_rows - len(df)
    print(f"   ✅ Removed {removed_no_price:,} listings with missing price")
    
    
    # ===== 2.4: Remove UNREALISTIC prices (outliers) =====
    # Some prices are clearly wrong:
    # - $4/night is probably a data entry error
    # - $1,000,000/night is probably a typo or luxury penthouse (we want normal listings)
    # So we keep only prices between $50 and $10,000 per night
    
    initial_rows = len(df)
    df = df[(df['price'] >= 50) & (df['price'] <= 10000)]
    # This line means: keep only rows where price is between 50 and 10,000
    removed_outliers = initial_rows - len(df)
    print(f"   ✅ Removed {removed_outliers:,} listings with unrealistic prices")
    
    
    # ===== 2.5: Create NEW USEFUL columns (Feature Engineering) =====
    # Feature Engineering = Creating new information from existing data
    # These new columns help us understand the data better
    
    # Feature 1: Price Category (Budget, Mid-range, Premium, Luxury)
    # Why? It's easier to understand "Budget" than "$923"
    df['price_category'] = pd.cut(
        df['price'],
        bins=[0, 1000, 2000, 4000, 10000],                    # Price ranges
        labels=['Budget', 'Mid-range', 'Premium', 'Luxury']   # Names for each range
    )
    # Example: If price is $923, it goes into "Budget" category
    
    
    # Feature 2: Estimated Monthly Revenue
    # Why? Shows how much money the host could make per month if fully booked
    # Formula: (nightly price) × (30 days) = monthly revenue
    df['estimated_monthly_revenue'] = df['price'] * 30
    # Example: $1,500/night × 30 days = $45,000/month
    
    
    # Feature 3: Value Score
    # Why? Combines rating + price to find "good deals"
    # Formula: (guest rating) ÷ (price) × 100 = value score
    # A high rating + low price = high value score = good deal!
    if 'review_scores_rating' in df.columns:
        # Make sure ratings are numbers (sometimes they might be text)
        df['review_scores_rating'] = pd.to_numeric(df['review_scores_rating'], errors='coerce')
        
        # Calculate value score (but avoid division errors)
        df['value_score'] = df['review_scores_rating'] / (df['price'] / 100)
        # This creates a score: high rating + low price = high score
    
    
    # Feature 4: Reviews per Month (for listings with reviews)
    # Why? Shows how popular/booked the listing is
    # Already in our data, but we'll handle missing values
    if 'reviews_per_month' not in df.columns:
        df['reviews_per_month'] = 0  # If missing, set to 0
    
    
    # Feature 5: Is it a "Popular" listing? (based on reviews)
    # Why? Helps identify which listings guests prefer
    df['is_popular'] = df['number_of_reviews'] >= 10
    # True = popular (10+ reviews), False = not popular (fewer than 10 reviews)
    
    
    print(f"   ✅ Created 5 new useful features")
    print(f"   📊 Final clean data has {len(df):,} listings")
    print(f"   📊 Price range: ฿{df['price'].min():.0f} — ฿{df['price'].max():.0f} per night")
    print(f"   📊 Average price: ฿{df['price'].mean():.0f} per night")
    
    return df


# ============================================================
# STEP 3: LOAD — Save clean data into a database
# ============================================================
# "Load" = Save the clean data somewhere safe and organized
# We use SQLite, which is a simple database that saves as a single file
# Why a database instead of just Excel?
#   - Can handle millions of rows without slowing down
#   - Can search and filter VERY fast
#   - Multiple people/apps can use it at the same time

def load(df, db_name='airbnb.db'):
    """
    This function saves our clean data into a SQLite database.
    
    Parameters:
        df: The cleaned dataframe from transform()
        db_name: Name of the database file to create (default: 'airbnb.db')
    
    Returns:
        engine: A connection to the database (so we can query it later)
    """
    print("\n💾 LOADING data into database...")
    
    # Create a connection to the database
    # SQLite will create a file called 'airbnb.db' if it doesn't exist
    engine = create_engine(f'sqlite:///{db_name}')
    
    # Save the dataframe to a table called 'listings' in the database
    # "if_exists='replace'" means: if the table exists, overwrite it with new data
    df.to_sql('listings', engine, if_exists='replace', index=False)
    # index=False means: don't save the row numbers as a column
    
    print(f"   ✅ Saved {len(df):,} listings to database '{db_name}'")
    print(f"   ✅ Table name: 'listings'")
    
    return engine


# ============================================================
# STEP 4: ANALYZE — Find patterns and insights using SQL
# ============================================================
# "Analyze" = Ask questions of our data using SQL
# SQL = Structured Query Language
# It's a simple language for asking questions to a database

def analyze(engine):
    """
    This function runs SQL queries to find insights from our data.
    
    What we'll find:
    1. Average price by neighborhood
    2. Price by room type
    3. Best value listings (high rating + low price)
    4. Popular listings (most reviews)
    5. Neighborhood statistics
    
    Parameters:
        engine: The database connection from load()
    
    Returns: None (just prints results)
    """
    print("\n🔍 ANALYZING data...")
    
    
    # ===== Analysis 1: Top 15 Most Expensive Neighborhoods =====
    print("\n🏘️ TOP 15 NEIGHBORHOODS BY AVERAGE PRICE:")
    query1 = """
        SELECT 
            neighbourhood_cleansed AS Neighborhood,
            COUNT(*) AS Total_Listings,
            ROUND(AVG(price), 0) AS Avg_Price,
            ROUND(MIN(price), 0) AS Cheapest,
            ROUND(MAX(price), 0) AS Most_Expensive,
            ROUND(AVG(review_scores_rating), 1) AS Avg_Rating
        FROM listings
        GROUP BY neighbourhood_cleansed
        HAVING COUNT(*) >= 10
        ORDER BY Avg_Price DESC
        LIMIT 15
    """
    # Explanation:
    # SELECT = pick these columns
    # COUNT(*) = how many listings per neighborhood
    # AVG(price) = average price
    # GROUP BY = group results by neighborhood
    # HAVING = filter (only neighborhoods with 10+ listings)
    # ORDER BY = sort by average price (highest first)
    # LIMIT 15 = show only top 15
    
    result1 = pd.read_sql(query1, engine)
    print(result1.to_string(index=False))
    
    
    # ===== Analysis 2: Price by Room Type =====
    print("\n\n🏠 AVERAGE PRICE BY ROOM TYPE:")
    query2 = """
        SELECT 
            room_type AS Room_Type,
            COUNT(*) AS Number_of_Listings,
            ROUND(AVG(price), 0) AS Avg_Price,
            ROUND(MIN(price), 0) AS Cheapest,
            ROUND(MAX(price), 0) AS Most_Expensive,
            ROUND(AVG(review_scores_rating), 1) AS Avg_Rating
        FROM listings
        GROUP BY room_type
        ORDER BY Avg_Price DESC
    """
    result2 = pd.read_sql(query2, engine)
    print(result2.to_string(index=False))
    
    
    # ===== Analysis 3: Best Value Listings =====
    print("\n\n💎 BEST VALUE LISTINGS (High Rating + Low Price):")
    query3 = """
        SELECT 
            name AS Listing_Name,
            neighbourhood_cleansed AS Neighborhood,
            room_type AS Room_Type,
            price AS Price_Per_Night,
            review_scores_rating AS Guest_Rating,
            number_of_reviews AS Total_Reviews,
            ROUND(value_score, 2) AS Value_Score
        FROM listings
        WHERE review_scores_rating >= 4.7
            AND price < 1200
            AND number_of_reviews >= 5
        ORDER BY value_score DESC
        LIMIT 10
    """
    # This finds listings that:
    # - Have high guest ratings (4.7+ stars)
    # - Have reasonable prices (under ฿1,200)
    # - Have enough reviews (5+) to be trustworthy
    
    result3 = pd.read_sql(query3, engine)
    if len(result3) > 0:
        print(result3.to_string(index=False))
    else:
        print("   (No listings found matching these criteria)")
    
    
    # ===== Analysis 4: Popular Listings (Most Reviews) =====
    print("\n\n⭐ TOP 10 MOST POPULAR LISTINGS (Most Guest Reviews):")
    query4 = """
        SELECT 
            name AS Listing_Name,
            neighbourhood_cleansed AS Neighborhood,
            room_type AS Room_Type,
            price AS Price_Per_Night,
            number_of_reviews AS Total_Reviews,
            review_scores_rating AS Guest_Rating,
            reviews_per_month AS Reviews_Per_Month
        FROM listings
        WHERE number_of_reviews > 0
        ORDER BY number_of_reviews DESC
        LIMIT 10
    """
    result4 = pd.read_sql(query4, engine)
    print(result4.to_string(index=False))
    
    
    # ===== Analysis 5: Price Statistics by Category =====
    print("\n\n📊 PRICE STATISTICS BY PRICE CATEGORY:")
    query5 = """
        SELECT 
            price_category AS Category,
            COUNT(*) AS Number_of_Listings,
            ROUND(AVG(price), 0) AS Avg_Price,
            ROUND(AVG(review_scores_rating), 1) AS Avg_Rating,
            ROUND(AVG(estimated_monthly_revenue), 0) AS Est_Monthly_Revenue
        FROM listings
        WHERE price_category IS NOT NULL
        GROUP BY price_category
        ORDER BY Avg_Price ASC
    """
    result5 = pd.read_sql(query5, engine)
    print(result5.to_string(index=False))
    
    
    # ===== Analysis 6: Superhost vs Regular Host Comparison =====
    print("\n\n👑 SUPERHOST vs REGULAR HOST COMPARISON:")
    query6 = """
        SELECT 
            CASE 
                WHEN host_is_superhost = 't' THEN 'Superhost'
                WHEN host_is_superhost = 'f' THEN 'Regular Host'
                ELSE 'Unknown'
            END AS Host_Type,
            COUNT(*) AS Number_of_Listings,
            ROUND(AVG(price), 0) AS Avg_Price,
            ROUND(AVG(review_scores_rating), 1) AS Avg_Rating,
            ROUND(AVG(number_of_reviews), 1) AS Avg_Reviews
        FROM listings
        WHERE host_is_superhost IS NOT NULL
        GROUP BY host_is_superhost
    """
    result6 = pd.read_sql(query6, engine)
    print(result6.to_string(index=False))
    
    return result1, result2, result4, result5


# ============================================================
# STEP 5: VISUALIZE — Create charts to show insights
# ============================================================
# "Visualize" = Create pictures (charts, graphs) from data
# Why? People understand charts much faster than numbers!
# Example: Looking at a chart, you instantly see trends
#          Looking at 1000 numbers, you see... numbers

def visualize(engine):
    """
    This function creates 4 charts showing key insights.
    
    Charts we'll create:
    1. Price Distribution (histogram) — shows how prices spread
    2. Average Price by Room Type (bar chart) — compares room types
    3. Market Breakdown by Price Category (pie chart) — shows market shares
    4. Top 10 Neighborhoods by Average Price (horizontal bar chart)
    
    Parameters:
        engine: The database connection from load()
    
    Returns: None (saves chart as image file)
    """
    print("\n📊 CREATING VISUALIZATIONS...")
    
    # Load all data from database
    df = pd.read_sql("SELECT * FROM listings", engine)
    
    # Create a 2x2 grid of charts
    # fig = the entire image
    # axes = the 4 individual chart areas
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    # figsize=(15, 12) means: width 15 inches, height 12 inches
    
    # Add a title to the entire image
    fig.suptitle('Bangkok Airbnb Market Intelligence Dashboard', 
                 fontsize=18, fontweight='bold', y=0.995)
    
    
    # ===== Chart 1: Price Distribution (Histogram) =====
    # Shows: How many listings at each price point
    # Why: See if prices cluster around certain values
    axes[0, 0].hist(df['price'], bins=50, color='steelblue', edgecolor='white')
    # bins=50 means: divide the price range into 50 buckets
    axes[0, 0].set_title('Distribution of Nightly Prices', fontsize=12, fontweight='bold')
    axes[0, 0].set_xlabel('Price (฿ per night)')
    axes[0, 0].set_ylabel('Number of Listings')
    axes[0, 0].grid(axis='y', alpha=0.3)
    # grid adds light lines to help read values
    
    
    # ===== Chart 2: Average Price by Room Type (Bar Chart) =====
    # Shows: Which room type is most expensive?
    if 'room_type' in df.columns:
        room_avg = df.groupby('room_type')['price'].mean().sort_values(ascending=False)
        colors = ['#ff5a5f', '#00a699', '#fc642d', '#484848']  # Airbnb colors!
        axes[0, 1].bar(room_avg.index, room_avg.values, color=colors[:len(room_avg)])
        axes[0, 1].set_title('Average Price by Room Type', fontsize=12, fontweight='bold')
        axes[0, 1].set_xlabel('Room Type')
        axes[0, 1].set_ylabel('Average Price (฿)')
        axes[0, 1].tick_params(axis='x', rotation=15)
        # rotation=15 tilts the text 15 degrees so it's readable
        
        # Add value labels on top of each bar
        for i, v in enumerate(room_avg.values):
            axes[0, 1].text(i, v + 50, f'฿{v:.0f}', ha='center', fontsize=9)
    
    
    # ===== Chart 3: Market Breakdown by Price Category (Pie Chart) =====
    # Shows: What % of listings are Budget vs Mid-range vs Premium?
    if 'price_category' in df.columns:
        category_counts = df['price_category'].value_counts()
        colors_pie = ['#00a699', '#ff5a5f', '#fc642d', '#484848']
        wedges, texts, autotexts = axes[1, 0].pie(
            category_counts.values, 
            labels=category_counts.index,
            autopct='%1.1f%%',  # Shows percentage on the pie
            colors=colors_pie[:len(category_counts)],
            startangle=90
        )
        axes[1, 0].set_title('Market Breakdown by Price Category', fontsize=12, fontweight='bold')
        
        # Make percentage text easier to read
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
    
    
    # ===== Chart 4: Top 10 Neighborhoods by Average Price =====
    # Shows: Which neighborhoods are most expensive?
    if 'neighbourhood_cleansed' in df.columns:
        top_neighborhoods = df.groupby('neighbourhood_cleansed')['price'].mean()
        top_neighborhoods = top_neighborhoods.sort_values(ascending=True).tail(10)
        # tail(10) = last 10 (highest average prices)
        
        axes[1, 1].barh(top_neighborhoods.index, top_neighborhoods.values, color='steelblue')
        # barh = horizontal bar chart (easier to read neighborhood names)
        axes[1, 1].set_title('Top 10 Neighborhoods by Average Price', fontsize=12, fontweight='bold')
        axes[1, 1].set_xlabel('Average Price (฿)')
        
        # Add value labels at the end of each bar
        for i, v in enumerate(top_neighborhoods.values):
            axes[1, 1].text(v + 50, i, f'฿{v:.0f}', va='center', fontsize=9)
    
    
    # Adjust spacing between subplots so they don't overlap
    plt.tight_layout()
    
    # Save the chart as an image file
    plt.savefig('outputs/airbnb_dashboard.png', dpi=300, bbox_inches='tight')
    print("   ✅ Chart saved as 'outputs/airbnb_dashboard.png'")
    
    # Display the chart on screen
    plt.show()


# ============================================================
# MAIN — Run the entire pipeline
# ============================================================
# This block runs when you execute the file
# It calls each function in order: Extract → Transform → Load → Analyze → Visualize

if __name__ == "__main__":
    # __name__ == "__main__" means "if this file is being run directly"
    # (not being imported by another file)
    
    print("=" * 60)
    print("🚀 AIRBNB BANGKOK PRICE INTELLIGENCE PIPELINE")
    print("=" * 60)
    
    # STEP 1: EXTRACT
    # Read the CSV file and load it into Python
    raw_data = extract('data/listings.csv')
    
    # STEP 2: TRANSFORM
    # Clean the data and create useful features
    clean_data = transform(raw_data)
    
    # STEP 3: LOAD
    # Save clean data to a database
    db_connection = load(clean_data)
    
    # STEP 4: ANALYZE
    # Run SQL queries to find insights
    analyze(db_connection)
    
    # STEP 5: VISUALIZE
    # Create charts
    visualize(db_connection)
    
    print("\n" + "=" * 60)
    print("🎉 PIPELINE COMPLETE!")
    print("=" * 60)
    print("\n✅ Your database 'airbnb.db' has been created")
    print("✅ Your chart 'airbnb_dashboard.png' has been saved")
    print("\n💡 Next step: Review the insights and share on your resume!")