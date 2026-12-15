import os
import json
import pandas as pd
import streamlit as st
import plotly.express as px

# =========================
# Page Configuration
# =========================

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")

st.set_page_config(
    page_title="Retail Sales Forecasting & Analytics Dashboard",
    layout="wide"
)

# =========================
# Helper Functions
# =========================

def clean_model_name(name):
    return (
        name.replace("Tuned ", "")
            .replace("Regression", "Reg.")
            .replace("Random Forest", "Rand. Forest")
            .replace("Gradient Boosting", "Grad. Boosting")
    )

# =========================
# Header
# =========================

st.title("Retail Sales Forecasting & Analytics Dashboard")

st.write(
    "Interactive machine learning dashboard for forecasting, model evaluation, "
    "HyperOpt optimization, and MLflow experiment tracking."
)

# =========================
# File Paths
# =========================

best_model_path = os.path.join(OUTPUT_DIR, "best_model_name.txt")
metrics_path = os.path.join(OUTPUT_DIR, "best_model_metrics.json")
comparison_path = os.path.join(OUTPUT_DIR, "tuned_model_comparison.csv")
predictions_path = os.path.join(OUTPUT_DIR, "best_model_predictions.csv")
importance_path = os.path.join(OUTPUT_DIR, "feature_importance.csv")

# =========================
# Best Model
# =========================

st.subheader("Best Model")

if os.path.exists(best_model_path):
    best_model_name = open(best_model_path).read().strip()
    st.success(best_model_name)
else:
    best_model_name = "Not available"
    st.warning("Best model file not found.")

# =========================
# Best Model Metrics
# =========================

st.subheader("Best Model Metrics")

if os.path.exists(metrics_path):
    with open(metrics_path, "r") as f:
        metrics = json.load(f)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("MAE", f"{metrics['MAE']:.2f}")
    col2.metric("RMSE", f"{metrics['RMSE']:.2f}")
    col3.metric("MAPE", f"{metrics['MAPE']:.2f}%")
    col4.metric("R²", f"{metrics['R2']:.3f}")

else:
    st.warning("Metrics file not found.")

# =========================
# Model Comparison
# =========================

if os.path.exists(comparison_path):
    st.subheader("Model Comparison")

    comparison = pd.read_csv(comparison_path)

    comparison["Model Short"] = comparison["Model"].apply(clean_model_name)

    st.write("All models scored on the same 97 test days (one-day-ahead forecasts):")

    display_cols = ["Model", "MAE", "RMSE", "MAPE", "R2"]
    available_cols = [col for col in display_cols if col in comparison.columns]

    st.dataframe(
        comparison[available_cols],
        use_container_width=True,
        hide_index=True
    )

    fig_rmse = px.bar(
        comparison.sort_values("RMSE", ascending=True),
        x="RMSE",
        y="Model Short",
        color="Model Short",
        orientation="h",
        title="RMSE Comparison Across Models",
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig_rmse.update_layout(
        xaxis_title="RMSE",
        yaxis_title="Model",
        title_x=0.5,
        showlegend=False,
        height=430,
        margin=dict(l=80, r=40, t=70, b=60)
    )

    fig_rmse.update_traces(
        texttemplate="%{x:.2f}",
        textposition="outside"
    )

    st.plotly_chart(fig_rmse, use_container_width=True)

    st.caption("Lower RMSE means better forecasting performance.")

else:
    st.warning("Model comparison file not found.")

# =========================
# Actual vs Predicted Sales
# =========================

if os.path.exists(predictions_path):

    st.subheader("Actual vs Predicted Sales")

    # Load predictions
    predictions = pd.read_csv(predictions_path)

    # Convert date column
    predictions["date"] = pd.to_datetime(predictions["date"])

    # Rename columns for cleaner legend labels
    pred_plot = predictions.set_index("date").asfreq("D").reset_index().rename(
        columns={
            "actual_unit_sales": "Actual Sales",
            "predicted_unit_sales": "Predicted Sales"
        }
    )

    # Create interactive Plotly line chart
    fig_pred = px.line(
        pred_plot,
        x="date",
        y=["Actual Sales", "Predicted Sales"],
        title="Actual vs Predicted Unit Sales",
        color_discrete_sequence=["#1f77b4", "#ff7f0e"]
    )

    # Clean lines + hover details
    fig_pred.update_traces(
        mode="lines",
        line=dict(width=2.5),
        hovertemplate=(
            "<b>Date:</b> %{x}<br>"
            "<b>Sales:</b> %{y:.2f}<br>"
            "<b>Series:</b> %{fullData.name}<br>"
            "<extra></extra>"
        )
    )

    # Layout improvements
    fig_pred.update_layout(
        xaxis_title="Date",
        yaxis_title="Unit Sales",
        title_x=0.5,
        legend_title_text="Series",
        height=520,
        margin=dict(l=60, r=40, t=70, b=60),
        hovermode="closest"
    )

    # Display chart
    st.plotly_chart(fig_pred, use_container_width=True)
    st.caption("25 Dec 2013 – 31 Jan 2014 is not in the test set: after two store closures the rolling features were undefined.")

    # Download predictions
    st.download_button(
        label="Download Predictions CSV",
        data=predictions.to_csv(index=False),
        file_name="best_model_predictions.csv",
        mime="text/csv"
    )

else:
    st.warning("Predictions file not found.")

# =========================
# Feature Importance
# =========================

if os.path.exists(importance_path):
    st.subheader("Feature Importance")

    importance = pd.read_csv(importance_path).head(15)

    fig_importance = px.bar(
        importance.sort_values("importance", ascending=True),
        x="importance",
        y="feature",
        orientation="h",
        color="importance",
        color_continuous_scale="Blues",
        title="Strongest predictors (|Ridge coefficient|, standardised features)"
    )

    fig_importance.update_layout(
        xaxis_title="|coefficient|",
        yaxis_title="Feature",
        title_x=0.5,
        height=570,
        margin=dict(l=120, r=40, t=70, b=60)
    )

    fig_importance.update_traces(
        texttemplate="%{x:.2f}",
        textposition="outside"
    )

    st.plotly_chart(fig_importance, use_container_width=True)

else:
    st.warning("Feature importance file not found.")

# =========================
# Key Business Insights
# =========================

st.subheader("Key Business Insights")

st.info("""
• Weekend sales are about 64% higher than weekday sales, so stock and staffing should follow the weekly cycle.

• Sales 7 and 14 days earlier are the strongest sales-history predictors: the same weekday last week matters more than yesterday.

• Tuned Ridge Regression and Holt-Winters tie (RMSE ≈ 102.5), about 22% better than the seasonal-naive forecast.

• The tree-based models did not beat the linear model: a simple, explainable model is enough for this series.
""")

# =========================
# Footer
# =========================

st.markdown("---")

st.caption(
    "Retail Sales Forecasting Dashboard | Built with Streamlit, Plotly, HyperOpt, MLflow, and Scikit-learn"
)