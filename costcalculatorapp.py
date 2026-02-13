import streamlit as st
import pandas as pd
from io import BytesIO
import plotly.express as px

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Manufacturing Cost Calculator",
    page_icon="💰",
    layout="wide"
)

# ================= HEADER =================
st.title("🏭 Manufacturing Cost Calculator")
st.markdown("Professional tool to calculate labor and material cost per unit and batch.")

st.divider()

# ================= SIDEBAR =================
st.sidebar.header("⚙️ Input Parameters")

# ---- LABOR INPUTS ----
st.sidebar.subheader("👷 Labor Inputs")
total_seconds = st.sidebar.number_input("Cycle Time (seconds)", min_value=0.0, value=60.0)
labor_rate = st.sidebar.number_input("Labor Rate ($/hour)", min_value=0.0, value=25.0)
labor_overhead_percent = st.sidebar.number_input("Labor Overhead (%)", min_value=0.0, value=30.0)

# ---- MATERIAL INPUTS ----
st.sidebar.subheader("📦 Material Inputs")
use_material = st.sidebar.checkbox("Include Material Cost")

material_cost = 0.0
material_overhead_percent = 0.0

if use_material:
    material_cost = st.sidebar.number_input("Material Cost ($)", min_value=0.0, value=5.0)
    material_overhead_percent = st.sidebar.number_input("Material Overhead (%)", min_value=0.0, value=10.0)

# ---- PRODUCTION INPUTS ----
st.sidebar.subheader("📊 Production")
quantity = st.sidebar.number_input("Production Quantity", min_value=1, value=1)

st.sidebar.divider()

# ================= CALCULATION =================
st.subheader("📊 Results")

if total_seconds <= 0:
    st.warning("⚠️ Please enter a valid cycle time.")
else:
    # ---- CALCULATIONS ----
    hours = total_seconds / 3600

    base_labor_cost = hours * labor_rate
    labor_overhead = base_labor_cost * (labor_overhead_percent / 100)
    total_labor_cost = base_labor_cost + labor_overhead

    total_material_cost = 0
    material_overhead = 0

    if use_material:
        material_overhead = material_cost * (material_overhead_percent / 100)
        total_material_cost = material_cost + material_overhead

    total_cost = total_labor_cost + total_material_cost

    cost_per_unit = total_cost
    total_batch_cost = total_cost * quantity

    # ================= KPI DISPLAY =================
    st.subheader("📈 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("⏱ Time (hrs)", f"{hours:.4f}")
    col2.metric("👷 Labor Cost", f"${total_labor_cost:.2f}")
    col3.metric("📦 Material Cost", f"${total_material_cost:.2f}")
    col4.metric("💰 Cost / Unit", f"${cost_per_unit:.2f}")

    st.divider()

    # ================= PRODUCTION SUMMARY =================
    st.subheader("🏭 Production Summary")
    col1, col2 = st.columns(2)
    col1.metric("Quantity", quantity)
    col2.metric("Total Batch Cost", f"${total_batch_cost:.2f}")

    st.divider()

    # ================= TABLE =================
    st.subheader("📋 Cost Breakdown Table")
    data = {
        "Component": ["Base Labor", "Labor Overhead", "Material", "Material Overhead", "Total Cost"],
        "Cost ($)": [
            base_labor_cost,
            labor_overhead,
            material_cost,
            material_overhead,
            total_cost
        ]
    }
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)

    # ================= PLOTLY BAR CHART =================
    st.subheader("📊 Cost Distribution")
    chart_df = df[df["Component"] != "Total Cost"]

    fig = px.bar(
        chart_df,
        x="Component",
        y="Cost ($)",
        text="Cost ($)",
        color="Component",
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"Cost ($)": "Cost ($)", "Component": "Cost Component"},
        title="Cost Breakdown"
    )
    fig.update_traces(texttemplate='$%{text:.2f}', textposition='outside')
    fig.update_layout(showlegend=False, yaxis=dict(title='Cost ($)', tickprefix='$'))
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ================= DOWNLOAD =================
    st.subheader("💾 Download Excel Report")
    def convert_to_excel():
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_export = df.copy()
            df_export["Labor Rate ($/hr)"] = labor_rate
            df_export["Labor Overhead (%)"] = labor_overhead_percent
            df_export["Material Overhead (%)"] = material_overhead_percent if use_material else 0
            df_export.to_excel(writer, index=False, sheet_name="Cost Breakdown")
        return output.getvalue()

    excel_data = convert_to_excel()

    st.download_button(
        label="📥 Download Excel Report",
        data=excel_data,
        file_name="manufacturing_cost_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.divider()

    # ================= FINAL =================
    st.success(f"💰 FINAL COST PER UNIT: ${cost_per_unit:.2f}")
    st.success(f"🏭 TOTAL BATCH COST: ${total_batch_cost:.2f}")

# ================= FOOTER =================
st.markdown("---")
st.caption("Manufacturing Costing Tool | Alpha Measurement Solutions")
