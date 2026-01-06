"""
Streamlit UI for Privacy-First Credit Scoring

Run with: streamlit run ui_app.py
"""

import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO

# Page config
st.set_page_config(
    page_title="Privacy-First Credit Scoring",
    page_icon="",
    layout="wide"
)

# API endpoint
API_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
    <style>
    /* Font Definitions */
    /* Importing Arial if not available, though standard websafe font */
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@100;300;400;700&display=swap'); /* Fallback/Similar if Arial fails load, but we force Arial below */

    /* Global Settings */
    html, body, [class*="css"] {
        font-family: 'Arial', sans-serif !important;
        background-color: #010C14; /* Primary */
        color: #FFFFFF; /* Secondary */
    }
    
    /* Main Container Margins */
    .block-container {
        padding-left: 100px !important;
        padding-right: 100px !important;
        max-width: 100% !important;
    }

    /* Headings - Arial Bold */
    h1 {
        font-family: 'Arial', sans-serif !important;
        font-size: 55px !important;
        font-weight: 700 !important; /* Bold */
        color: #FFFFFF !important;
        padding-bottom: 20px;
    }

    h2 {
        font-family: 'Arial', sans-serif !important;
        font-size: 40px !important;
        font-weight: 700 !important; /* Bold */
        color: #FFFFFF !important;
    }

    h3 {
        font-family: 'Arial', sans-serif !important;
        font-size: 32px !important;
        font-weight: 700 !important; /* Bold */
        color: #FFFFFF !important;
    }

    /* Sub-Headings - Arial Light */
    h4 {
        font-family: 'Arial', sans-serif !important;
        font-size: 24px !important;
        font-weight: 300 !important; /* Light */
        color: #FFFFFF !important;
    }

    h5 {
        font-family: 'Arial', sans-serif !important;
        font-size: 20px !important;
        font-weight: 300 !important; /* Light */
        color: #FFFFFF !important;
    }

    h6 {
        font-family: 'Arial', sans-serif !important;
        font-size: 18px !important;
        font-weight: 300 !important; /* Light */
        color: #FFFFFF !important;
    }

    /* Buttons */
    .stButton > button {
        font-family: 'Arial', sans-serif !important;
        font-size: 24px !important;
        font-weight: 700 !important; /* Bold */
        border-radius: 12px !important;
        background-color: #E2E2B6 !important; /* Brand Color */
        color: #010C14 !important; /* Primary Text */
        border: none !important;
        padding: 12px 28px !important;
        height: auto !important;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #8A2BE2, #EE82EE) !important; /* Gradient - Violet */
        color: #FFFFFF !important;
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(138, 43, 226, 0.4);
    }

    /* Input Fields */
    .stTextInput > div > div > input {
        background-color: #0d1b26 !important;
        color: #FFFFFF !important;
        border-radius: 8px;
    }

    /* DataFrame & Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #333;
    }
    
    /* Specific Classes */
    .big-score {
        font-family: 'Arial', sans-serif;
        font-size: 80px;
        font-weight: 700;
        text-align: center;
        padding: 20px;
        color: #E2E2B6; /* Brand Color */
        text-shadow: 0 0 20px rgba(226, 226, 182, 0.3);
    }
    
    .risk-badge {
        font-family: 'Arial', sans-serif;
        font-size: 30px;
        font-weight: 700;
        text-align: center;
        padding: 15px;
        border-radius: 12px;
        margin: 15px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Preservation of risk colors */
    .excellent { background-color: #4CAF50; color: white; }
    .good { background-color: #8BC34A; color: white; }
    .fair { background-color: #FFC107; color: black; }
    .poor { background-color: #F44336; color: white; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #00080F;
        border-right: 1px solid #1a2634;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 18px !important;
        font-weight: 300 !important; /* Light for tabs */
    }
    
    .stTabs [aria-selected="true"] p {
        font-weight: 700 !important; /* Bold for selected */
        color: #E2E2B6 !important;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("Privacy-First Credit Scoring")
st.markdown("**Calculate credit scores WITHOUT storing personal information**")

# Sidebar - Privacy Info
with st.sidebar:
    st.header("Privacy Guarantee")
    st.markdown("""
    ### What Gets Destroyed:
    - Transaction IDs
    - User IDs
    - Descriptions (merchant names)
    - Categories
    
    ### What We Keep:
    - Behavioral patterns
    - Cashflow health
    - Financial discipline
    - Transaction timing
    
    **Result:** Credit score with ZERO reverse mapping possible.
    """)
    
    # API Status
    st.markdown("---")
    st.subheader("API Status")
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        if response.status_code == 200:
            health = response.json()
            st.success("API Connected")
            st.write(f"Model Loaded: {'Yes' if health['model_loaded'] else 'No'}")
        else:
            st.error("API Error")
    except:
        st.error("API Offline")
        st.info("Start API with: `python src/api/app.py`")

# Main content
tab1, tab2, tab3 = st.tabs(["Upload & Score", "Sample Data", "How It Works"])

with tab1:
    st.header("Upload Transaction Data")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV file with transactions",
            type=['csv'],
            help="Expected columns: type, amount, balance (optional: txn_id, user_id, description, category)"
        )
    
    with col2:
        st.info("""
        **CSV Format:**
        ```
        type,amount,balance
        credit,5000,5000
        debit,50,4950
        debit,30,4920
        ```
        
        **Privacy:** System generates 1000 synthetic transactions to ensure anonymity.
        """)
    
    if uploaded_file is not None:
        # Show preview
        df = pd.read_csv(uploaded_file)
        st.subheader("Data Preview")
        st.dataframe(df.head(10), use_container_width=True)
        
        st.write(f"**Rows:** {len(df)} | **Columns:** {', '.join(df.columns)}")
        
        # Process button
        if st.button("Calculate Credit Score", type="primary", use_container_width=True):
            with st.spinner("Processing... (Destroying identifiers → Generating 1000 synthetic transactions → Scoring)"):
                try:
                    # Reset file pointer
                    uploaded_file.seek(0)
                    
                    # Call API with fixed 1000 synthetic transactions
                    files = {'file': (uploaded_file.name, uploaded_file, 'text/csv')}
                    data = {'n_synthetic': 1000}
                    
                    response = requests.post(
                        f"{API_URL}/full-pipeline",
                        files=files,
                        data=data,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        # Display results
                        st.success("Credit Score Calculated!")
                        
                        # Score display
                        col1, col2, col3 = st.columns([1, 2, 1])
                        
                        with col2:
                            # Credit score gauge
                            score = result['credit_score']
                            
                            fig = go.Figure(go.Indicator(
                                mode = "gauge+number",
                                value = score,
                                domain = {'x': [0, 1], 'y': [0, 1]},
                                title = {'text': "Credit Score", 'font': {'size': 24}},
                                gauge = {
                                    'axis': {'range': [300, 900], 'tickwidth': 1},
                                    'bar': {'color': "darkblue"},
                                    'steps': [
                                        {'range': [300, 549], 'color': "#ff4444"},  # Poor: Red
                                        {'range': [550, 649], 'color': "#ffaa00"},  # Fair: Orange  
                                        {'range': [650, 749], 'color': "#ffff00"},  # Good: Yellow
                                        {'range': [750, 900], 'color': "#44ff44"}   # Excellent: Green
                                    ],
                                    'threshold': {
                                        'line': {'color': "red", 'width': 4},
                                        'thickness': 0.75,
                                        'value': score
                                    }
                                }
                            ))
                            
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)
                        
                        # Risk level badge
                        risk_level = result['risk_level']
                        risk_emoji = result['risk_emoji']
                        risk_class = risk_level.lower()
                        
                        st.markdown(
                            f'<div class="risk-badge {risk_class}">{risk_emoji} {risk_level} Risk</div>',
                            unsafe_allow_html=True
                        )
                        
                        # Explanation
                        st.subheader("Explanation")
                        st.write(result['explanation'])
                        
                        # Component Breakdown
                        st.subheader("Component Breakdown")
                        
                        components = result.get('components', {})
                        if components:
                            # Create component score chart
                            comp_names = [
                                'Cash Flow Stability (30%)',
                                'Spending Discipline (25%)',
                                'Balance Survival (25%)',
                                'Savings & Retention (10%)',
                                'Shock Absorption (10%)'
                            ]
                            comp_keys = [
                                'cash_flow_stability',
                                'spending_discipline',
                                'balance_survival',
                                'savings_retention',
                                'shock_absorption'
                            ]
                            comp_scores = [components.get(key, {}).get('score', 0) for key in comp_keys]
                            
                            fig_bar = go.Figure([go.Bar(
                                x=comp_scores,
                                y=comp_names,
                                orientation='h',
                                marker_color=['#4CAF50', '#8BC34A', '#FFC107', '#FF9800', '#FF5722'],
                                text=[f"{s:.0f}" for s in comp_scores],
                                textposition='auto'
                            )])
                        
                            fig_bar.update_layout(
                                title="Component Scores (0-100)",
                                xaxis_title="Score",
                                yaxis_title="Component",
                                xaxis={'range': [0, 100]},
                                height=400
                            )
                            
                            st.plotly_chart(fig_bar, use_container_width=True)
                        else:
                            st.warning("No component data available")
                        
                        # Metrics
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Credit Score", f"{score}/900")
                        with col2:
                            st.metric("Privacy Safe", "YES" if result['privacy_safe'] else "NO")
                        
                        # Privacy guarantee
                        st.success("**Privacy Guarantee:** No personal identifiers were used or stored in this calculation.")
                        
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to API. Make sure it's running: `python src/api/app.py`")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

with tab2:
    st.header("Sample Data")
    st.markdown("Use the provided sample data to test the system:")
    
    try:
        sample_df = pd.read_csv("data/raw/transactions.csv")
        st.dataframe(sample_df.head(20), use_container_width=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Transactions", len(sample_df))
        with col2:
            st.metric("Total Credits", len(sample_df[sample_df['type'] == 'credit']))
        with col3:
            st.metric("Total Debits", len(sample_df[sample_df['type'] == 'debit']))
        
        # Download button
        csv = sample_df.to_csv(index=False)
        st.download_button(
            label="Download Sample CSV",
            data=csv,
            file_name="sample_transactions.csv",
            mime="text/csv"
        )
        
    except FileNotFoundError:
        st.warning("Sample data file not found at `data/raw/transactions.csv`")

with tab3:
    st.header("How It Works")
    
    st.markdown("""
    ## Privacy-First Architecture
    
    ### Traditional Credit Scoring (What We DON'T Do):
    ```
    User uploads: "Paid $1200 to ABC Apartments" 
    System infers: "This is rent" → "Lives at ABC Apartments" 
    Result: Identity linkable, privacy violated
    ```
    
    ### Our Approach:
    ```
    User uploads: "Paid $1200 to ABC Apartments"
    System sees: "Large regular debit with low volatility"
    System thinks: "Rent-like behavior pattern" (but doesn't KNOW it's rent)
    Result: Behavioral pattern captured, identity destroyed
    ```
    
    ## Processing Pipeline
    
    ### Step 1: Upload
    - You upload transaction CSV
    - Columns like `txn_id`, `user_id`, `description`, `category` are noted
    
    ### Step 2: Sanitization
    - **PERMANENTLY DESTROY** semantic identifiers
    - Keep only: `type` (credit/debit), `amount`, `balance`
    - No reverse mapping possible
    
    ### Step 3: Synthetic Generation
    - Generate synthetic transactions preserving behavioral patterns
    - Add noise to prevent fingerprinting
    - Output: Privacy-safe synthetic dataset
    
    ### Step 4: Feature Extraction
    - Extract behavioral features:
      - Income stability
      - Spending volatility
      - Balance trends
      - Transaction consistency
    - **NO personal information in features**
    
    ### Step 5: Credit Scoring
    - Machine learning model scores behavior
    - Returns: Credit score (300-900)
    - Returns: Explanation based on patterns
    
    ## Privacy Guarantees
    
    **You CANNOT:**
    - Identify which merchant was visited
    - Link transactions back to individuals
    - Infer what was purchased
    - Reconstruct spending narratives
    - Reverse engineer original data
    
    **This is irreversible by design.**
    
    ## What the Model Learns
    
    The model learns patterns like:
    - "Regular large credits" = Stable income
    - "Low spending volatility" = Financial discipline
    - "Positive balance trend" = Savings behavior
    - "Consistent timing" = Organized finances
    
    **NOT patterns like:**
    - "Shops at Starbucks" (we don't know merchants)
    - "Pays rent to John Doe" (we don't know payees)
    - "Bought groceries at Walmart" (we don't know categories)
    
    ## Use Cases
    
    - **Lending:** Score creditworthiness without PII exposure
    - **Financial wellness:** Assess financial health anonymously
    - **Research:** Study financial behavior without privacy concerns
    - **Compliance:** Meet privacy regulations (GDPR, CCPA)
    """)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center'>
        <p>Privacy-First Credit Scoring MVP | Built with Streamlit & FastAPI</p>
        <p>Source: <a href='https://github.com/yourusername/credit_score_mvp'>GitHub</a></p>
    </div>
""", unsafe_allow_html=True)
