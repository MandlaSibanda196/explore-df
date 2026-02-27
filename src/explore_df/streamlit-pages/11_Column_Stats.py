import streamlit as st
import pandas as pd
import numpy as np

# Header section
st.title(":material/analytics: Column Statistics", anchor=False)
st.caption("Comprehensive statistical summary of all columns in your dataset")
st.write("")

df = st.session_state['df']

# Add column selection options
with st.container(border=True):
    st.subheader("Filter Options", anchor=False)

    col1, col2 = st.columns(2)

    with col1:
        # Column type filter
        column_type = st.radio(
            "Column Type",
            ["All Columns", "Numeric Only", "Categorical Only", "Datetime Only"],
            horizontal=True
        )

    with col2:
        # Search/filter specific columns
        if len(df.columns) > 10:
            selected_columns = st.multiselect(
                "Select Specific Columns (optional)",
                options=df.columns.tolist(),
                default=None,
                placeholder="All columns selected"
            )
        else:
            selected_columns = None

# Filter dataframe based on selection
filtered_df = df.copy()

if selected_columns:
    filtered_df = df[selected_columns]

# Apply column type filter
if column_type == "Numeric Only":
    numeric_cols = filtered_df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) == 0:
        st.warning(":material/warning: No numeric columns found in the dataset.")
        st.stop()
    filtered_df = filtered_df[numeric_cols]
elif column_type == "Categorical Only":
    categorical_cols = filtered_df.select_dtypes(include=['object', 'category']).columns
    if len(categorical_cols) == 0:
        st.warning(":material/warning: No categorical columns found in the dataset.")
        st.stop()
    filtered_df = filtered_df[categorical_cols]
elif column_type == "Datetime Only":
    datetime_cols = filtered_df.select_dtypes(include=['datetime64']).columns
    if len(datetime_cols) == 0:
        st.warning(":material/warning: No datetime columns found in the dataset.")
        st.stop()
    filtered_df = filtered_df[datetime_cols]

# Display statistics based on column types
st.divider()

# Numeric Statistics
numeric_cols = filtered_df.select_dtypes(include=[np.number]).columns
if len(numeric_cols) > 0:
    with st.container(border=True):
        st.subheader(":material/functions: Numeric Column Statistics", anchor=False)
        st.caption(f"Statistical summary for {len(numeric_cols)} numeric column(s)")

        # Get describe statistics for numeric columns
        numeric_stats = filtered_df[numeric_cols].describe()

        # Add additional statistics
        additional_stats = pd.DataFrame({
            col: {
                'missing': filtered_df[col].isna().sum(),
                'missing_pct': f"{(filtered_df[col].isna().sum() / len(filtered_df) * 100):.2f}%",
                'zeros': (filtered_df[col] == 0).sum(),
                'unique': filtered_df[col].nunique(),
                'skewness': filtered_df[col].skew(),
                'kurtosis': filtered_df[col].kurtosis()
            } for col in numeric_cols
        }).T

        # Combine statistics
        combined_numeric = pd.concat([numeric_stats, additional_stats.T])

        # Format for display
        st.dataframe(
            combined_numeric.style.format("{:.2f}", na_rep="-"),
            use_container_width=True,
            height=min(500, len(combined_numeric) * 35 + 100)
        )

        # Add explanation
        with st.expander("Understanding Numeric Statistics", icon=":material/info:"):
            st.markdown("""
            **Standard Statistics:**
            - **count**: Number of non-null values
            - **mean**: Average value
            - **std**: Standard deviation (measure of spread)
            - **min**: Minimum value
            - **25%**: First quartile (25th percentile)
            - **50%**: Median (50th percentile)
            - **75%**: Third quartile (75th percentile)
            - **max**: Maximum value

            **Additional Metrics:**
            - **missing**: Number of missing/null values
            - **missing_pct**: Percentage of missing values
            - **zeros**: Count of zero values
            - **unique**: Number of unique values
            - **skewness**: Measure of asymmetry (0 = symmetric, >0 = right-skewed, <0 = left-skewed)
            - **kurtosis**: Measure of tail heaviness (>0 = heavy tails, <0 = light tails)
            """)

# Categorical Statistics
categorical_cols = filtered_df.select_dtypes(include=['object', 'category']).columns
if len(categorical_cols) > 0:
    st.write("")
    with st.container(border=True):
        st.subheader(":material/label: Categorical Column Statistics", anchor=False)
        st.caption(f"Statistical summary for {len(categorical_cols)} categorical column(s)")

        # Get describe statistics for categorical columns
        categorical_stats = filtered_df[categorical_cols].describe()

        # Add additional statistics
        additional_cat_stats = pd.DataFrame({
            col: {
                'missing': filtered_df[col].isna().sum(),
                'missing_pct': f"{(filtered_df[col].isna().sum() / len(filtered_df) * 100):.2f}%",
                'empty_strings': (filtered_df[col] == '').sum() if filtered_df[col].dtype == 'object' else 0,
                'mode': filtered_df[col].mode()[0] if len(filtered_df[col].mode()) > 0 else None,
            } for col in categorical_cols
        }).T

        # Combine statistics
        combined_categorical = pd.concat([categorical_stats, additional_cat_stats.T])

        st.dataframe(
            combined_categorical,
            use_container_width=True,
            height=min(500, len(combined_categorical) * 35 + 100)
        )

        # Add explanation
        with st.expander("Understanding Categorical Statistics", icon=":material/info:"):
            st.markdown("""
            **Standard Statistics:**
            - **count**: Number of non-null values
            - **unique**: Number of unique values
            - **top**: Most frequently occurring value
            - **freq**: Frequency of the most common value

            **Additional Metrics:**
            - **missing**: Number of missing/null values
            - **missing_pct**: Percentage of missing values
            - **empty_strings**: Count of empty string values
            - **mode**: Most common value (may differ from 'top' in edge cases)
            """)

# Datetime Statistics
datetime_cols = filtered_df.select_dtypes(include=['datetime64']).columns
if len(datetime_cols) > 0:
    st.write("")
    with st.container(border=True):
        st.subheader(":material/calendar_month: Datetime Column Statistics", anchor=False)
        st.caption(f"Statistical summary for {len(datetime_cols)} datetime column(s)")

        datetime_stats = pd.DataFrame({
            col: {
                'count': filtered_df[col].notna().sum(),
                'missing': filtered_df[col].isna().sum(),
                'missing_pct': f"{(filtered_df[col].isna().sum() / len(filtered_df) * 100):.2f}%",
                'min': filtered_df[col].min(),
                'max': filtered_df[col].max(),
                'range': filtered_df[col].max() - filtered_df[col].min() if filtered_df[col].notna().any() else None,
                'unique': filtered_df[col].nunique(),
            } for col in datetime_cols
        }).T

        st.dataframe(
            datetime_stats,
            use_container_width=True,
            height=min(500, len(datetime_stats) * 35 + 100)
        )

        # Add explanation
        with st.expander("Understanding Datetime Statistics", icon=":material/info:"):
            st.markdown("""
            **Datetime Metrics:**
            - **count**: Number of non-null datetime values
            - **missing**: Number of missing/null values
            - **missing_pct**: Percentage of missing values
            - **min**: Earliest datetime value
            - **max**: Latest datetime value
            - **range**: Time span between min and max
            - **unique**: Number of unique datetime values
            """)

# Summary section
st.divider()
with st.container(border=True):
    st.subheader("Overall Summary", anchor=False)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Columns", len(filtered_df.columns))

    with col2:
        st.metric("Numeric", len(numeric_cols))

    with col3:
        st.metric("Categorical", len(categorical_cols))

    with col4:
        st.metric("Datetime", len(datetime_cols))

    # Data completeness
    st.write("")
    total_cells = filtered_df.shape[0] * filtered_df.shape[1]
    missing_cells = filtered_df.isna().sum().sum()
    completeness = ((total_cells - missing_cells) / total_cells * 100) if total_cells > 0 else 0

    st.caption("**Data Completeness:**")
    st.progress(completeness / 100)
    st.write(f"{completeness:.2f}% complete ({total_cells - missing_cells:,} of {total_cells:,} cells)")
