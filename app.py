import streamlit as st
import pandas as pd
import plotly.express as px
import io

from sentiment import analyze_sentiment
from database import create_database, save_feedback, get_feedback


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="InsightX | Customer Intelligence",
    page_icon="📊",
    layout="wide"
)

create_database()


# ==================================================
# PREMIUM DARK THEME
# ==================================================

st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: #111c32;
    border-right: 1px solid #263650;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #172740, #1e3150);
    border: 1px solid #304766;
    padding: 20px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #94a3b8;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
}

.stButton > button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
}

.stButton > button:hover {
    background: #1d4ed8;
    color: white;
}

div[data-testid="stForm"] {
    background: #142139;
    border: 1px solid #304766;
    padding: 20px;
    border-radius: 14px;
}

hr {
    border-color: #263650;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD DATABASE
# ==================================================

def load_data():

    data = get_feedback()

    columns = [
        "ID",
        "Customer",
        "Product",
        "Review",
        "Sentiment",
        "Compound",
        "Date"
    ]

    return pd.DataFrame(data, columns=columns)


df = load_data()


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("# 📊 InsightX")

    st.caption("CUSTOMER INTELLIGENCE PLATFORM")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Overview",
            "Submit Feedback",
            "Feedback Explorer"
        ]
    )

    st.divider()

    st.caption("ENTREPRENEURSHIP DEVELOPMENT")
    st.caption("Group 5 | Customer Analytics")


# ==================================================
# MAIN HEADER
# ==================================================

st.title("Customer Intelligence")

st.caption(
    "Understand customer emotions. "
    "Discover business opportunities."
)


# ==================================================
# PAGE 1: SUBMIT FEEDBACK
# ==================================================

if page == "Submit Feedback":

    st.header("📝 Customer Feedback")

    st.caption("Collect and analyze customer opinions.")

    with st.form("feedback_form", clear_on_submit=True):

        name = st.text_input("Customer Name")

        product = st.text_input("Product or Service")

        review = st.text_area(
            "Customer Review",
            placeholder="Tell us about your experience..."
        )

        submitted = st.form_submit_button(
            "Analyze & Save Feedback",
            use_container_width=True
        )

        if submitted:

            if name.strip() and product.strip() and review.strip():

                result = analyze_sentiment(review)

                save_feedback(
                    name.strip(),
                    product.strip(),
                    review.strip(),
                    result["sentiment"],
                    result["compound"]
                )

                st.success(
                    "Feedback successfully analyzed and saved!"
                )

                st.markdown("### Analysis Result")

                st.metric(
                    "Detected Sentiment",
                    result["sentiment"]
                )

                st.metric(
                    "Compound Sentiment Score",
                    round(result["compound"], 4)
                )

                st.caption(
                    "Compound score ranges from -1 "
                    "(most negative) to +1 (most positive)."
                )

            else:

                st.warning("Please complete all fields.")


# ==================================================
# PAGE 2: BUSINESS OVERVIEW
# ==================================================

elif page == "Overview":

    st.header("📈 Business Overview")

    if not df.empty:

        total = len(df)

        positive = int(
            (df["Sentiment"] == "Positive").sum()
        )

        negative = int(
            (df["Sentiment"] == "Negative").sum()
        )

        neutral = int(
            (df["Sentiment"] == "Neutral").sum()
        )

        # ------------------------------------------
        # KPI CARDS
        # ------------------------------------------

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Reviews", total)
        c2.metric("Positive Reviews", positive)
        c3.metric("Negative Reviews", negative)
        c4.metric("Neutral Reviews", neutral)

        st.divider()

        # ------------------------------------------
        # CUSTOMER FEEDBACK INDICATORS
        # ------------------------------------------

        st.subheader("Customer Feedback Indicators")

        positive_rate = positive / total * 100
        negative_rate = negative / total * 100
        neutral_rate = neutral / total * 100

        s1, s2, s3 = st.columns(3)

        s1.metric(
            "Positive Feedback Rate",
            f"{positive_rate:.1f}%"
        )

        s2.metric(
            "Negative Feedback Rate",
            f"{negative_rate:.1f}%"
        )

        s3.metric(
            "Neutral Feedback Rate",
            f"{neutral_rate:.1f}%"
        )

        st.caption(
            "These percentages represent the share of reviews "
            "in each sentiment category, not a survey-based "
            "customer satisfaction score."
        )

        st.divider()

        # ------------------------------------------
        # SENTIMENT DISTRIBUTION
        # ------------------------------------------

        left, right = st.columns(2)

        counts = (
            df["Sentiment"]
            .value_counts()
            .reindex(
                ["Positive", "Negative", "Neutral"],
                fill_value=0
            )
            .rename_axis("Sentiment")
            .reset_index(name="Reviews")
        )

        with left:

            st.subheader("Sentiment Distribution")

            fig = px.pie(
                counts,
                names="Sentiment",
                values="Reviews",
                hole=0.65,
                color="Sentiment",
                color_discrete_map={
                    "Positive": "#22c55e",
                    "Negative": "#ef4444",
                    "Neutral": "#f59e0b"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=10, r=10),
                legend_title_text=""
            )

            st.plotly_chart(fig, width="stretch")

        # ------------------------------------------
        # PRODUCT FEEDBACK ANALYSIS
        # ------------------------------------------

        with right:

            st.subheader("Product Feedback Analysis")

            product_data = (
                df.groupby(["Product", "Sentiment"])
                .size()
                .reset_index(name="Reviews")
            )

            fig2 = px.bar(
                product_data,
                x="Product",
                y="Reviews",
                color="Sentiment",
                barmode="group",
                color_discrete_map={
                    "Positive": "#22c55e",
                    "Negative": "#ef4444",
                    "Neutral": "#f59e0b"
                }
            )

            fig2.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20)
            )

            st.plotly_chart(fig2, width="stretch")

        st.divider()

        # ------------------------------------------
        # PRODUCT PERFORMANCE RANKING
        # ------------------------------------------

        st.subheader("🏆 Product Performance Ranking")

        product_summary = pd.crosstab(
            df["Product"],
            df["Sentiment"]
        )

        product_summary = product_summary.reindex(
            columns=["Positive", "Negative", "Neutral"],
            fill_value=0
        )

        product_summary["Total Reviews"] = (
            product_summary.sum(axis=1)
        )

        product_summary["Positive Rate"] = (
            product_summary["Positive"]
            / product_summary["Total Reviews"] * 100
        )

        product_summary["Negative Rate"] = (
            product_summary["Negative"]
            / product_summary["Total Reviews"] * 100
        )

        best_product = product_summary["Positive Rate"].idxmax()

        worst_product = product_summary["Negative Rate"].idxmax()

        p1, p2 = st.columns(2)

        p1.metric(
            "🏆 Best Performing Product",
            best_product,
            f"{product_summary.loc[best_product, 'Positive Rate']:.1f}% positive"
        )

        p2.metric(
            "⚠️ Needs Most Attention",
            worst_product,
            f"{product_summary.loc[worst_product, 'Negative Rate']:.1f}% negative"
        )

        st.markdown("### Product Performance Details")

        st.dataframe(
            product_summary.sort_values(
                "Positive Rate",
                ascending=False
            ).round(1),
            width="stretch"
        )

        performance_chart = (
            product_summary[
                ["Positive Rate", "Negative Rate"]
            ]
            .reset_index()
            .melt(
                id_vars="Product",
                var_name="Feedback Type",
                value_name="Percentage"
            )
        )

        fig3 = px.bar(
            performance_chart,
            x="Product",
            y="Percentage",
            color="Feedback Type",
            barmode="group",
            color_discrete_map={
                "Positive Rate": "#22c55e",
                "Negative Rate": "#ef4444"
            },
            title="Product-wise Feedback Performance"
        )

        fig3.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Feedback Percentage (%)"
        )

        st.plotly_chart(fig3, width="stretch")

        st.divider()

        # ------------------------------------------
        # CUSTOMER COMPLAINT INSIGHTS
        # ------------------------------------------

        st.subheader("🔍 Customer Complaint Insights")

        complaints = df[
            df["Sentiment"] == "Negative"
        ]

        if not complaints.empty:

            complaint_counts = (
                complaints.groupby("Product")
                .size()
                .sort_values(ascending=False)
            )

            st.warning(
                f"{len(complaints)} negative customer reviews "
                "require attention."
            )

            for product, count in complaint_counts.items():

                st.write(
                    f"🔴 **{product}** — "
                    f"{count} negative review(s)"
                )

            st.markdown("**Customer complaints:**")

            st.dataframe(
                complaints[
                    ["Customer", "Product", "Review"]
                ],
                width="stretch",
                hide_index=True
            )

        else:

            st.success("No negative customer reviews found!")

        st.divider()

        # ------------------------------------------
        # BUSINESS RECOMMENDATIONS
        # ------------------------------------------

        st.subheader("💡 Business Recommendations")

        if negative > positive:

            st.warning(
                "Negative feedback exceeds positive feedback. "
                "Investigate product quality and customer complaints."
            )

        elif positive > negative:

            st.success(
                "Positive feedback exceeds negative feedback. "
                "Continue improving the customer experience."
            )

        else:

            st.info(
                "Positive and negative feedback are balanced. "
                "Look for opportunities to improve."
            )

        if negative > 0:

            st.markdown("**Products requiring attention:**")

            negative_products = (
                df[df["Sentiment"] == "Negative"]
                .groupby("Product")
                .size()
                .sort_values(ascending=False)
            )

            for product, count in negative_products.items():

                st.write(
                    f"🔴 {product}: {count} negative review(s)"
                )

        if positive > 0:

            st.markdown(
                "**Business strength:** "
                "Use positive customer feedback to identify "
                "features worth maintaining."
            )

        st.divider()

        # ------------------------------------------
        # RECENT CUSTOMER REVIEWS
        # ------------------------------------------

        st.subheader("📝 Recent Customer Reviews")

        st.dataframe(
            df[
                [
                    "Customer",
                    "Product",
                    "Review",
                    "Sentiment",
                    "Date"
                ]
            ].head(10),
            width="stretch",
            hide_index=True
        )

        st.divider()

        # ==========================================
        # COMPLETE EXCEL ANALYTICS REPORT
        # ==========================================

        st.subheader("📥 Download Complete Analytics Report")

        st.caption(
            "Export customer reviews, sentiment statistics "
            "and product performance into one Excel workbook."
        )

        report_buffer = io.BytesIO()

        with pd.ExcelWriter(
            report_buffer,
            engine="openpyxl"
        ) as writer:

            # SHEET 1: CUSTOMER REVIEWS

            df.to_excel(
                writer,
                sheet_name="Customer Reviews",
                index=False
            )

            # SHEET 2: SENTIMENT SUMMARY

            summary_report = pd.DataFrame({
                "Metric": [
                    "Total Reviews",
                    "Positive Reviews",
                    "Negative Reviews",
                    "Neutral Reviews",
                    "Positive Rate (%)",
                    "Negative Rate (%)",
                    "Neutral Rate (%)"
                ],

                "Value": [
                    total,
                    positive,
                    negative,
                    neutral,
                    round(positive_rate, 2),
                    round(negative_rate, 2),
                    round(neutral_rate, 2)
                ]
            })

            summary_report.to_excel(
                writer,
                sheet_name="Sentiment Summary",
                index=False
            )

            # SHEET 3: PRODUCT ANALYSIS

            product_report = (
                product_summary
                .reset_index()
                .sort_values(
                    "Positive Rate",
                    ascending=False
                )
                .round(2)
            )

            product_report.to_excel(
                writer,
                sheet_name="Product Analysis",
                index=False
            )

        report_buffer.seek(0)

        st.download_button(
            label="📊 Download Complete Excel Report",
            data=report_buffer.getvalue(),
            file_name="InsightX_Analytics_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    else:

        st.info(
            "No feedback available yet. "
            "Submit your first customer review!"
        )


# ==================================================
# PAGE 3: FEEDBACK EXPLORER
# ==================================================

elif page == "Feedback Explorer":

    st.header("🔎 Feedback Explorer")

    if not df.empty:

        search = st.text_input(
            "Search customer, product or review"
        )

        sentiment_filter = st.selectbox(
            "Filter by Sentiment",
            [
                "All",
                "Positive",
                "Negative",
                "Neutral"
            ]
        )

        filtered = df.copy()

        if search:

            mask = (
                filtered["Customer"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered["Product"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered["Review"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            )

            filtered = filtered[mask]

        if sentiment_filter != "All":

            filtered = filtered[
                filtered["Sentiment"] == sentiment_filter
            ]

        st.caption(
            f"{len(filtered)} matching customer reviews"
        )

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        csv = filtered.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Feedback CSV",
            csv,
            "customer_feedback.csv",
            "text/csv"
        )

    else:

        st.info("No customer feedback records available.")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "InsightX | Customer Feedback & Sentiment Analysis "
    "System | Group 5"
)