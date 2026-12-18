import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Amazon Product Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .main {background-color: #f7f8fc;}
    [data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e8eaf0;
    }
    h1, h2, h3 {color: #18243b;}
</style>
""", unsafe_allow_html=True)

st.title("📊 Amazon Product Sales Analysis")
st.caption("Interactive dashboard for product ratings, prices, discounts, reviews and monthly purchases.")

uploaded_file = st.sidebar.file_uploader("Upload your cleaned Amazon CSV file", type=["csv"])

@st.cache_data
def load_data(file):
    return pd.read_csv(file)

if uploaded_file is not None:
    df = load_data(uploaded_file)
else:
    st.info("Upload amazon_products_sales_data_cleaned.csv using the sidebar to view your dashboard.")
    st.stop()

required_columns = [
    "product_title", "product_rating", "total_reviews",
    "purchased_last_month", "discounted_price", "original_price",
    "discount_percentage", "product_category"
]
missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error("The uploaded CSV is missing these required columns: " + ", ".join(missing))
    st.stop()

numeric_columns = [
    "product_rating", "total_reviews", "purchased_last_month",
    "discounted_price", "original_price", "discount_percentage"
]
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["product_category"] = df["product_category"].fillna("Unknown").astype(str)
df["product_title"] = df["product_title"].fillna("Untitled product").astype(str)

# Sidebar filters
st.sidebar.header("Filter products")
categories = sorted(df["product_category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Product category",
    categories,
    default=categories
)

min_rating = float(df["product_rating"].min()) if df["product_rating"].notna().any() else 0.0
max_rating = float(df["product_rating"].max()) if df["product_rating"].notna().any() else 5.0
rating_range = st.sidebar.slider(
    "Product rating",
    min_value=0.0,
    max_value=5.0,
    value=(max(0.0, min_rating), min(5.0, max_rating)),
    step=0.1
)

min_discount = float(df["discount_percentage"].min()) if df["discount_percentage"].notna().any() else 0.0
max_discount = float(df["discount_percentage"].max()) if df["discount_percentage"].notna().any() else 100.0
discount_range = st.sidebar.slider(
    "Discount percentage",
    min_value=0.0,
    max_value=100.0,
    value=(max(0.0, min_discount), min(100.0, max_discount)),
    step=1.0
)

filtered = df[df["product_category"].isin(selected_categories)].copy()
filtered = filtered[
    filtered["product_rating"].between(rating_range[0], rating_range[1], inclusive="both")
    & filtered["discount_percentage"].between(discount_range[0], discount_range[1], inclusive="both")
]

if filtered.empty:
    st.warning("No products match the selected filters. Change the filters and try again.")
    st.stop()

# KPI cards
st.subheader("Overview")
total_products = len(filtered)
avg_rating = filtered["product_rating"].mean()
avg_discount = filtered["discount_percentage"].mean()
total_monthly_purchases = filtered["purchased_last_month"].sum()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Products", f"{total_products:,.0f}")
k2.metric("Average rating", f"{avg_rating:.2f} / 5" if pd.notna(avg_rating) else "N/A")
k3.metric("Average discount", f"{avg_discount:.1f}%" if pd.notna(avg_discount) else "N/A")
k4.metric("Monthly purchases", f"{total_monthly_purchases:,.0f}" if pd.notna(total_monthly_purchases) else "N/A")

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Products by category")
    category_counts = (
        filtered.groupby("product_category")
        .size()
        .reset_index(name="product_count")
        .sort_values("product_count", ascending=False)
    )
    fig = px.bar(
        category_counts,
        x="product_category",
        y="product_count",
        color="product_count",
        labels={"product_category": "Category", "product_count": "Number of products"},
        title="Number of products in each category"
    )
    fig.update_layout(showlegend=False, xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Average rating by category")
    rating_by_category = (
        filtered.groupby("product_category", as_index=False)["product_rating"]
        .mean()
        .dropna()
        .sort_values("product_rating", ascending=False)
    )
    fig = px.bar(
        rating_by_category,
        x="product_category",
        y="product_rating",
        color="product_rating",
        range_y=[0, 5],
        labels={"product_category": "Category", "product_rating": "Average rating"},
        title="Average customer rating"
    )
    fig.update_layout(showlegend=False, xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("Top products by monthly purchases")
    top_purchased = (
        filtered.dropna(subset=["purchased_last_month"])
        .nlargest(10, "purchased_last_month")
        .sort_values("purchased_last_month")
    )
    if not top_purchased.empty:
        fig = px.bar(
            top_purchased,
            x="purchased_last_month",
            y="product_title",
            orientation="h",
            labels={
                "purchased_last_month": "Purchased last month",
                "product_title": "Product"
            },
            title="Top 10 products"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Monthly purchase information is not available.")

with right:
    st.subheader("Discount distribution")
    discount_data = filtered.dropna(subset=["discount_percentage"])
    if not discount_data.empty:
        fig = px.histogram(
            discount_data,
            x="discount_percentage",
            nbins=25,
            labels={"discount_percentage": "Discount (%)"},
            title="How discounts are distributed"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Discount information is not available.")

st.divider()

st.subheader("Product details")
search_text = st.text_input("Search by product name")
table_df = filtered.copy()
if search_text:
    table_df = table_df[
        table_df["product_title"].str.contains(search_text, case=False, na=False)
    ]

display_columns = [
    col for col in [
        "product_title", "product_category", "product_rating",
        "total_reviews", "purchased_last_month", "discounted_price",
        "original_price", "discount_percentage", "is_best_seller",
        "is_sponsored", "has_coupon", "buy_box_availability",
        "product_page_url"
    ] if col in table_df.columns
]

st.dataframe(
    table_df[display_columns],
    use_container_width=True,
    hide_index=True
)

csv_data = table_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_data,
    file_name="filtered_amazon_products.csv",
    mime="text/csv"
)

st.caption("Note: Monthly purchases are the dataset's reported values. They should not be interpreted as verified sales.")
