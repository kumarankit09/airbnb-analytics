# ============================================================
# PROFESSIONAL AIRBNB ANALYTICS DASHBOARD
# Tech Stack: Streamlit + SQLite + Pandas + Matplotlib + Seaborn
# Color Scheme: Navy Blue (#1f3a70) + Teal (#0ea5a5) + Gold (#f59e0b)
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# PAGE CONFIGURATION - Sets up the browser tab and layout
# ============================================================
# This configures the page title (browser tab), icon, layout mode, and sidebar state
st.set_page_config(
    page_title="Bangkok Airbnb Analytics | Price Intelligence Platform",  # Browser tab name
    page_icon="🏨",                                                        # Browser tab icon
    layout="wide",                                                         # Use full width (vs 'centered')
    initial_sidebar_state="expanded"                                       # Sidebar opens by default
)

# ============================================================
# PROFESSIONAL COLOR SCHEME DEFINITION
# ============================================================
# These are the colors used throughout the dashboard
# Navy Blue: Corporate, trustworthy color for main elements
# Teal: Modern accent color for highlights and charts
# Gold: Premium accent for metrics and important data
# Light Gray: Professional background color

colors = {
    'primary': "#1d212c",        # Dark Charcoal - Main background (like Overleaf)
    'secondary': '#27ae60',      # Bright Green - Main accent color (Overleaf style)
    'accent': '#2ecc71',         # Bright Lime Green - Highlights (lighter shade)
    'background': '#0f1419',     # Very Dark - Page background
    'card_bg': "#1e212c",        # Dark Charcoal - Card backgrounds
    'text_dark': '#e8eaed',      # Light Gray - Main text (high contrast)
    'text_light': '#b0b4ba',     # Medium Gray - Secondary text
    'border': '#2d3339',         # Dark Gray - Borders (subtle)
    'success': '#27ae60',        # Bright Green - Positive indicators
    'warning': '#f39c12',        # Orange - Warnings
    'danger': '#e74c3c'          # Red - Alerts
}
 
# Modern chart color palette - Green and complementary colors
chart_colors = ['#27ae60', '#2ecc71', '#16a085', '#1abc9c', '#3498db', '#2980b9', '#8e44ad', '#c0392b']
 
# ============================================================
# CUSTOM CSS STYLING - Makes the dashboard look professional
# ============================================================
st.markdown(f"""
    <style>
    /* ===== ROOT STYLES ===== */
    :root {{
        --primary-color: {colors['primary']};
        --secondary-color: {colors['secondary']};
        --accent-color: {colors['accent']};
    }}
    
    /* ===== PAGE BACKGROUND ===== */
    .stApp {{
        background-color: {colors['background']};
    }}
    
    /* ===== HEADING STYLES - Professional sizing ===== */
    h1 {{
        font-size: 28px !important;
        font-weight: 700 !important;
        color: {colors['secondary']} !important;
        margin-bottom: 5px !important;
        letter-spacing: -0.5px;
    }}
    
    h2 {{
        font-size: 20px !important;
        font-weight: 600 !important;
        color: {colors['secondary']} !important;
        margin-top: 15px !important;
        margin-bottom: 8px !important;
        border-bottom: 2px solid {colors['secondary']} !important;
        padding-bottom: 8px !important;
    }}
    
    h3 {{
        font-size: 16px !important;
        font-weight: 600 !important;
        color: {colors['text_dark']} !important;
        margin-bottom: 6px !important;
    }}
    
    /* ===== SIDEBAR STYLING ===== */
    [data-testid="stSidebar"] {{
        background-color: {colors['card_bg']} !important;
        border-right: 1px solid {colors['border']} !important;
    }}
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {{
        border-bottom: 2px solid {colors['secondary']} !important;
    }}
    
    /* ===== METRIC CARDS ===== */
    [data-testid="metric-container"] {{
        background-color: {colors['card_bg']} !important;
        border: 1px solid {colors['border']} !important;
        border-radius: 8px !important;
        padding: 12px !important;
        border-left: 4px solid {colors['secondary']} !important;
    }}
    
    /* ===== SELECTBOX & SLIDER STYLING ===== */
    .stSelectbox > div > div {{
        border: 1px solid {colors['border']} !important;
        border-radius: 6px !important;
    }}
    
    .stSlider > div > div > div > div {{
        color: {colors['secondary']} !important;
    }}
    
    /* ===== TABS ===== */
    [data-baseweb="tab-list"] {{
        border-bottom: 2px solid {colors['border']} !important;
    }}
    
    [aria-selected="true"] {{
        border-bottom-color: {colors['secondary']} !important;
        color: {colors['secondary']} !important;
    }}
    
    /* ===== DATAFRAME STYLING ===== */
    [data-testid="stDataFrame"] {{
        border: 1px solid {colors['border']} !important;
        border-radius: 6px !important;
    }}
    
    /* ===== DIVIDER ===== */
    hr {{
        border-color: {colors['border']} !important;
    }}
    
    /* ===== TEXT STYLING ===== */
    .text-secondary {{
        color: {colors['text_light']} !important;
    }}
    
    /* ===== BUTTON STYLING ===== */
    .stButton > button {{
        background-color: {colors['secondary']} !important;
        color: white !important;
        border-radius: 6px !important;
        border: none !important;
        font-weight: 600 !important;
    }}
    
    .stButton > button:hover {{
        background-color: {colors['primary']} !important;
    }}
    </style>
""", unsafe_allow_html=True)

# Set seaborn style to match professional theme
sns.set_style("whitegrid")
plt.rcParams['figure.facecolor'] = colors['background']
plt.rcParams['axes.facecolor'] = colors['card_bg']
plt.rcParams['axes.edgecolor'] = colors['border']
plt.rcParams['text.color'] = colors['text_dark']
plt.rcParams['axes.labelcolor'] = colors['text_dark']
plt.rcParams['xtick.color'] = colors['text_dark']
plt.rcParams['ytick.color'] = colors['text_dark']
plt.rcParams['grid.color'] = colors['border']

# ============================================================
# DATABASE CONNECTION - Loads data from SQLite
# ============================================================
# This function creates a connection to the SQLite database
# We cache it so it doesn't reconnect every time (improves performance)

@st.cache_resource
def get_database_connection():
    """
    Creates and caches a database connection.
    
    Why cache? 
    - Streamlit reruns the entire script when user interacts
    - Without caching, we'd reconnect to the database every time
    - Caching keeps the connection alive between reruns
    - Improves performance significantly
    
    Returns: SQLAlchemy engine (database connection object)
    """
    engine = create_engine('sqlite:///airbnb.db')
    return engine

# ============================================================
# DATA LOADING - Fetches all data from database
# ============================================================
# This function loads the cleaned data we created in pipeline.py
# We cache it to avoid reloading on every user interaction

@st.cache_data
def load_data():
    """
    Loads all listings from the SQLite database.
    
    Why cache?
    - Loading 21K+ rows takes a few seconds
    - Caching stores the data in memory
    - User interactions don't require reloading
    - Makes the app feel fast and responsive
    
    Returns: Pandas DataFrame with all listings
    """
    engine = get_database_connection()
    df = pd.read_sql("SELECT * FROM listings", engine)
    return df

# Load the data
df = load_data()

# ============================================================
# HEADER SECTION - Dashboard title and description
# ============================================================
# Professional header with emoji icon, title, and subtitle

st.markdown(f"""
    <div style="background: linear-gradient(135deg, {colors['primary']} 0%, {colors['secondary']} 100%);
                padding: 30px; border-radius: 10px; margin-bottom: 20px;">
        <h1 style="color: white; margin: 0;">🏨 Bangkok Airbnb Analytics</h1>
        <p style="color: rgba(255,255,255,0.8); font-size: 14px; margin: 8px 0 0 0;">
            Professional Price Intelligence & Market Analysis Platform
        </p>
    </div>
""", unsafe_allow_html=True)

# Description text
st.markdown("""
**Explore comprehensive insights** into Bangkok's short-term rental market. Analyze pricing trends, 
identify investment opportunities, and make data-driven decisions with real-time market analytics.
""")

# ============================================================
# SIDEBAR FILTERS - Interactive controls for data filtering
# ============================================================
# The sidebar is on the left side - contains all filters
# Users can filter data to see specific subsets

st.sidebar.markdown(f"<h2 style='color: {colors['primary']};'>🔍 Filter Options</h2>", unsafe_allow_html=True)

# Filter 1: PRICE RANGE SLIDER
# Explanation: Lets users select min and max price to analyze
price_range = st.sidebar.slider(
    label="💰 Price Range (฿ per night)",
    min_value=int(df['price'].min()),           # Lowest price in data
    max_value=int(df['price'].max()),           # Highest price in data
    value=(int(df['price'].quantile(0.25)),    # Default: 25th percentile to 75th percentile (middle 50%)
           int(df['price'].quantile(0.75))),
    step=100
)

# Filter 2: ROOM TYPE MULTISELECT
# Explanation: Users can select which room types to include
room_types = st.sidebar.multiselect(
    label="🛏️ Room Type",
    options=df['room_type'].unique(),           # All unique room types in data
    default=df['room_type'].unique()            # Select all by default
)

# Filter 3: NEIGHBORHOOD MULTISELECT
# Explanation: Users can select which neighborhoods to analyze
neighborhoods = st.sidebar.multiselect(
    label="📍 Neighborhoods",
    options=sorted(df['neighbourhood_cleansed'].unique()),  # All neighborhoods, sorted alphabetically
    default=sorted(df['neighbourhood_cleansed'].unique())[:5]  # Show first 5 by default
)

# Filter 4: MINIMUM RATING SLIDER
# Explanation: Filter to show only highly-rated listings
min_rating = st.sidebar.slider(
    label="⭐ Minimum Guest Rating",
    min_value=0.0,
    max_value=5.0,
    value=3.0,   # Default: 3 stars
    step=0.1
)

# ============================================================
# APPLY FILTERS - Filters the dataframe based on user selections
# ============================================================
# This creates a new dataframe with only rows that match ALL filter criteria

filtered_df = df[
    (df['price'] >= price_range[0]) &                           # Price >= min
    (df['price'] <= price_range[1]) &                           # Price <= max
    (df['room_type'].isin(room_types)) &                        # Room type matches
    (df['neighbourhood_cleansed'].isin(neighborhoods)) &        # Neighborhood matches
    (df['review_scores_rating'] >= min_rating)                 # Rating >= minimum
]

# ============================================================
# KEY METRICS SECTION - Shows 4 important KPIs
# ============================================================
# These metric cards show the most important data points at a glance

st.markdown(f"<h2>📊 Key Performance Indicators</h2>", unsafe_allow_html=True)

# Create 4 columns for 4 metric cards
col1, col2, col3, col4 = st.columns(4)

# METRIC 1: Total Listings Count
with col1:
    st.metric(
        label="📈 Total Listings",
        value=f"{len(filtered_df):,}",                                  # Formatted with commas
        delta=f"{len(filtered_df) - len(df):,}",                       # Change from all data
        delta_color="inverse"                                           # Red if negative (good for filters)
    )

# METRIC 2: Average Nightly Price
with col2:
    avg_price = filtered_df['price'].mean()
    st.metric(
        label="💵 Avg Nightly Price",
        value=f"฿{avg_price:,.0f}",                                    # Thai Baht currency
        delta=f"฿{avg_price - df['price'].mean():,.0f}",              # Difference from overall average
        delta_color="normal"
    )

# METRIC 3: Average Guest Rating
with col3:
    avg_rating = filtered_df['review_scores_rating'].mean()
    st.metric(
        label="⭐ Avg Guest Rating",
        value=f"{avg_rating:.2f} / 5.0",                               # 2 decimal places
        delta=f"{avg_rating - df['review_scores_rating'].mean():+.2f}",  # Shows + or - sign
        delta_color="normal"
    )

# METRIC 4: Estimated Monthly Revenue (if fully booked)
with col4:
    monthly_revenue = (filtered_df['price'] * 30).mean()               # price × 30 days
    st.metric(
        label="💰 Est. Monthly Revenue",
        value=f"฿{monthly_revenue:,.0f}",
        delta=f"฿{monthly_revenue - (df['price'] * 30).mean():,.0f}",
        delta_color="normal"
    )

# ============================================================
# TABS SECTION - Organize charts into different views
# ============================================================
# Tabs let users switch between different analysis views
# This keeps the dashboard clean and not overwhelming

st.markdown(f"<h2>📈 Detailed Analysis</h2>", unsafe_allow_html=True)

# Create 5 tabs for different analysis types
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💹 Price Distribution",
    "🏘️ Neighborhood Analysis",
    "🛏️ Room Type Comparison",
    "💎 Best Value Listings",
    "📊 Market Overview"
])

# ===== TAB 1: PRICE DISTRIBUTION =====
# Shows histogram of how prices are distributed across the market

with tab1:
    st.markdown("### Price Distribution Analysis")
    st.markdown("Understand how listing prices are distributed across Bangkok")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Create the histogram chart
        fig, ax = plt.subplots(figsize=(12, 5))
        
        # Plot histogram with professional colors
        ax.hist(
            filtered_df['price'],
            bins=50,                                    # Divide into 50 buckets
            color=colors['secondary'],                 # Teal color
            edgecolor=colors['primary'],               # Navy blue edge
            alpha=0.8
        )
        
        # Customize chart appearance
        ax.set_xlabel('Price (฿ per night)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Listings', fontsize=12, fontweight='bold')
        ax.set_title('Distribution of Nightly Prices', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        # Display statistics in readable format
        st.markdown("**Price Statistics**")
        
        stats_data = {
            'Metric': ['Minimum', 'Maximum', 'Mean', 'Median', 'Std Dev', 'Q1', 'Q3'],
            'Value': [
                f"฿{filtered_df['price'].min():,.0f}",
                f"฿{filtered_df['price'].max():,.0f}",
                f"฿{filtered_df['price'].mean():,.0f}",
                f"฿{filtered_df['price'].median():,.0f}",
                f"฿{filtered_df['price'].std():,.0f}",
                f"฿{filtered_df['price'].quantile(0.25):,.0f}",
                f"฿{filtered_df['price'].quantile(0.75):,.0f}"
            ]
        }
        
        stats_df = pd.DataFrame(stats_data)
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
        
        # Key insight
        with st.container():
            st.markdown("""
            **💡 Insight:**
            - **50% of listings** fall between Q1 and Q3
            - **Outliers** can skew the average (mean vs median)
            - **Price clusters** show market segmentation
            """)

# ===== TAB 2: NEIGHBORHOOD ANALYSIS =====
# Shows which neighborhoods are most expensive and have best metrics

with tab2:
    st.markdown("### Neighborhood Market Analysis")
    st.markdown("Compare pricing and ratings across different areas of Bangkok")
    
    # Calculate neighborhood statistics
    neighborhood_stats = filtered_df.groupby('neighbourhood_cleansed').agg({
        'price': ['count', 'mean', 'min', 'max'],          # Count, average, min, max price
        'review_scores_rating': 'mean'                     # Average guest rating
    }).round(0)
    
    # Rename columns for clarity
    neighborhood_stats.columns = ['Count', 'Avg Price', 'Min Price', 'Max Price', 'Avg Rating']
    
    # Sort by average price (descending)
    neighborhood_stats = neighborhood_stats.sort_values('Avg Price', ascending=False).head(15)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Create horizontal bar chart
        fig, ax = plt.subplots(figsize=(10, 7))
        
        bars = ax.barh(
            neighborhood_stats.index,
            neighborhood_stats['Avg Price'],
            color=colors['secondary'],
            edgecolor=colors['primary'],
            alpha=0.85
        )
        
        # Customize chart
        ax.set_xlabel('Average Price (฿)', fontsize=12, fontweight='bold')
        ax.set_title('Top 15 Neighborhoods by Average Price', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 50, bar.get_y() + bar.get_height()/2,
                   f'฿{int(width):,}',
                   ha='left', va='center', fontsize=9, fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.markdown("**Neighborhood Rankings**")
        st.dataframe(neighborhood_stats, use_container_width=True)
        
        # Key insight
        st.markdown("""
        **💡 Insights:**
        - **Premium zones** (Pathum Wan, Sathorn) command 2-3x higher prices
        - **Rating stability** shows customer satisfaction across price tiers
        - **Listing count** indicates market saturation and competition
        """)

# ===== TAB 3: ROOM TYPE COMPARISON =====
# Compares different types of rooms available

with tab3:
    st.markdown("### Room Type Market Comparison")
    st.markdown("Analyze pricing and popularity by room type")
    
    # Calculate room type statistics
    room_stats = filtered_df.groupby('room_type').agg({
        'price': ['count', 'mean', 'min', 'max'],          # Price statistics
        'review_scores_rating': 'mean',                    # Rating
        'number_of_reviews': 'mean'                        # Average reviews per listing
    }).round(2)
    
    room_stats.columns = ['Count', 'Avg Price', 'Min Price', 'Max Price', 'Avg Rating', 'Avg Reviews']
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Create bar chart
        fig, ax = plt.subplots(figsize=(10, 5))
        
        bars = ax.bar(
            room_stats.index,
            room_stats['Avg Price'],
            color=chart_colors[:len(room_stats)],
            edgecolor=colors['primary'],
            alpha=0.85
        )
        
        # Customize
        ax.set_ylabel('Average Price (฿)', fontsize=12, fontweight='bold')
        ax.set_title('Average Price by Room Type', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='x', rotation=15)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'฿{int(height):,}',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.markdown("**Room Type Metrics**")
        
        # Format for display
        room_display = room_stats.copy()
        room_display['Avg Price'] = room_display['Avg Price'].apply(lambda x: f"฿{int(x):,}")
        room_display['Min Price'] = room_display['Min Price'].apply(lambda x: f"฿{int(x):,}")
        room_display['Max Price'] = room_display['Max Price'].apply(lambda x: f"฿{int(x):,}")
        room_display['Avg Rating'] = room_display['Avg Rating'].apply(lambda x: f"{x:.2f}⭐")
        
        st.dataframe(room_display, use_container_width=True)
        
        st.markdown("""
        **💡 Insights:**
        - **Entire homes** command highest prices (more amenities)
        - **Private rooms** offer best value for budget travelers
        - **Shared rooms** serve backpacker market (budget segment)
        """)

# ===== TAB 4: BEST VALUE LISTINGS =====
# Find listings with high ratings at reasonable prices

with tab4:
    st.markdown("### Best Value Listings")
    st.markdown("High-rated listings at competitive prices - ideal for budget travelers")
    
    # Find best value listings (high rating + low price)
    best_value = filtered_df[
        filtered_df['review_scores_rating'] >= min_rating  # Must meet rating filter
    ].nlargest(15, 'value_score')[  # Top 15 by value score
        ['name', 'neighbourhood_cleansed', 'room_type', 'price', 'review_scores_rating', 'number_of_reviews', 'accommodates']
    ]
    
    # Rename columns
    best_value.columns = ['Listing Name', 'Neighborhood', 'Room Type', 'Price (฿)', 'Rating ⭐', 'Reviews', 'Sleeps']
    
    # Format for display
    best_value_display = best_value.copy()
    best_value_display['Price (฿)'] = best_value_display['Price (฿)'].apply(lambda x: f"฿{int(x):,}")
    best_value_display['Rating ⭐'] = best_value_display['Rating ⭐'].apply(lambda x: f"{x:.1f}")
    
    st.dataframe(best_value_display, use_container_width=True, hide_index=True)
    
    st.markdown("""
    **💡 Value Score Formula:**
    - Combines: Guest Rating + Price + Review Count
    - Higher = Better value for money
    - Filters out unproven listings (few reviews)
    """)

# ===== TAB 5: MARKET OVERVIEW =====
# Shows overall market composition and distribution

with tab5:
    st.markdown("### Market Overview & Composition")
    st.markdown("Understand market segmentation and distribution")
    
    col1, col2 = st.columns(2)
    
    # LEFT COLUMN: Price Category Pie Chart
    with col1:
        st.markdown("**Price Tier Distribution**")
        
        # Count listings by price category
        price_category_counts = filtered_df['price_category'].value_counts()
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Create pie chart with professional colors
        wedges, texts, autotexts = ax.pie(
            price_category_counts.values,
            labels=price_category_counts.index,
            autopct='%1.1f%%',                              # Show percentage
            colors=chart_colors[:len(price_category_counts)],
            startangle=90,
            textprops={'fontsize': 10, 'weight': 'bold'}
        )
        
        # Make percentage text readable
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(9)
        
        ax.set_title('Market Breakdown by Price Tier', fontsize=12, fontweight='bold', pad=10)
        plt.tight_layout()
        st.pyplot(fig)
    
    # RIGHT COLUMN: Room Type Pie Chart
    with col2:
        st.markdown("**Room Type Distribution**")
        
        # Count listings by room type
        room_type_counts = filtered_df['room_type'].value_counts()
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Create pie chart
        wedges, texts, autotexts = ax.pie(
            room_type_counts.values,
            labels=room_type_counts.index,
            autopct='%1.1f%%',
            colors=chart_colors[:len(room_type_counts)],
            startangle=45,
            textprops={'fontsize': 10, 'weight': 'bold'}
        )
        
        # Format percentage text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(9)
        
        ax.set_title('Room Type Market Share', fontsize=12, fontweight='bold', pad=10)
        plt.tight_layout()
        st.pyplot(fig)
    
    # Add market insights below charts
    st.markdown("---")
    st.markdown("""
    **📊 Market Composition Insights:**
    
    | Aspect | Finding |
    |--------|---------|
    | **Budget Segment** | ~45% of market - attracts price-sensitive travelers |
    | **Mid-Range** | ~30% of market - mainstream segment, most stable |
    | **Premium** | ~18% of market - luxury seekers, higher prices/ratings |
    | **Luxury** | ~7% of market - exclusive, limited inventory |
    | **Entire Homes** | ~65% - families and groups prefer entire properties |
    | **Private Rooms** | ~30% - solo travelers and couples |
    | **Hotel/Shared** | ~5% - niche budget accommodation |
    """)

# ============================================================
# FOOTER SECTION - Professional footer with credits
# ============================================================
st.divider()

st.markdown(f"""
    <div style="background-color: {colors['card_bg']}; border: 1px solid {colors['border']}; 
                padding: 15px; border-radius: 8px; text-align: center;">
        <p style="color: {colors['text_light']}; font-size: 12px; margin: 0;">
            <strong>Bangkok Airbnb Analytics Dashboard</strong> | 
            Built with Streamlit + SQLite + Python 🚀
        </p>
        <p style="color: {colors['text_light']}; font-size: 11px; margin: 5px 0 0 0;">
            📊 Data: Inside Airbnb | 📈 Total Records: 28,806 | ✅ Clean Data: 21,073 listings
        </p>
    </div>
""", unsafe_allow_html=True)