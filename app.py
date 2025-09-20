import streamlit as st
import pandas as pd

st.title("Data Magic") #Page title

st.markdown("### 📂 Drag and Drop your CSV file below")
uploaded_file = st.file_uploader(
    "Drop CSV here or click to browse", 
    type=["csv"], 
    label_visibility="collapsed"
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)
    st.success("File Uploaded successfully") #display if file is uploaded successfully

    st.subheader("Filter Rows")

    filter_col = st.selectbox("Choose a column to filter", df.columns)
    filter_value = st.text_input("Enter a value to filter for")

    if filter_value:
        df = df[df[filter_col].astype(str).str.contains(filter_value, case=False, na=False)]
        st.success(f"showing rows where '{filter_col}' countains '{filter_value}'")

    columns = st.multiselect("Choose columns to display", df.columns.tolist(), default=df.columns.tolist())

    sort_by = st.selectbox("sort by column", df.columns)
    ascending = st.radio("sort order", ["Ascending","Descending"]) == "Ascending"

    df = df.sort_values(by=sort_by, ascending=ascending)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label = "Download filtered data as CSV",
        data = csv,
        file_name = "filtered_data.csv",
        mime="text/csv"
    )

    st.subheader("preview of data") #show preview of the data
    st.dataframe(df[columns].head())
    
    st.subheader("Data Summary") #show basic info
    st.write(df.describe())

    st.subheader("Visualize a Column")

    numeric_cols = df.select_dtypes(include=["int", "float"]).columns.tolist()

    if len(numeric_cols) > 0:
        st.write("Numeric columns:", numeric_cols)
        selected_columns = st.multiselect("Select column(s) to visualize", numeric_cols, default=numeric_cols[:1])
        chart_type = st.radio("Select chart type", ["Line chart", "Bar Chart", "Scatter Plot", "Histogram"])

        st.subheader(f"{chart_type} of {', '.join(selected_columns)}")
        if chart_type == "Line chart":
            chart_data = df[selected_columns].dropna().reset_index()
            chart_data = chart_data.set_index("index")
            st.line_chart(chart_data)


        elif chart_type == "Bar Chart":
            chart_data = df[selected_columns].dropna().reset_index()
            chart_data = chart_data.set_index("index")
            st.bar_chart(chart_data)


        elif chart_type == "Scatter Plot":
            x_col = st.selectbox("Select X-axis column", numeric_cols, key="x_axis")
            y_col = st.selectbox("Select Y-axis column", numeric_cols, key="y_axis")
            st.subheader(f"Scatter Plot of {y_col} vs {x_col}")
            st.vega_lite_chart(df, {
                "mark": {"type": "point", "tooltip": True},
                "encoding": {
    "x": {"field": x_col, "type": "quantitative"},
    "y": {"field": y_col, "type": "quantitative"},
    "tooltip": [{"field": x_col}, {"field": y_col}]
}

            })
        elif chart_type == "Histogram":
            hist_col = st.selectbox("Select a column for histogram", numeric_cols, key="hist_col")
            bins = st.slider("Number of bins", min_value=5, max_value=50, value=10)
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots()
            ax.hist(df[hist_col], bins=bins, color="skyblue", edgecolor="black")
            ax.set_title(f"Histogram of {hist_col}")
            ax.set_ylabel("Frequecy")
            st.pyplot(fig)
    else: st.warning("No numeric columns available for charting")

 
    