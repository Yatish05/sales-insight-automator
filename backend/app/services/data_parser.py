import pandas as pd
import io
import logging

logger = logging.getLogger(__name__)

def parse_sales_file(file_content: bytes, filename: str) -> dict:
    """
    Parses a CSV or Excel file and returns a dictionary containing a textual 
    representation for the LLM and extracted metrics (total_sales, etc.).
    """
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_content))
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(file_content))
        else:
            raise ValueError("Unsupported file format")

        if df.empty:
            return "The uploaded file contains no data."

        # Generate a summary to ensure we don't blow up the LLM context limits
        # We can pass the first few rows and summary statistics.
        
        summary = []
        summary.append(f"Total Rows: {len(df)}")
        summary.append(f"Columns: {', '.join(df.columns)}")
        
        # Describe numeric columns
        numeric_df = df.select_dtypes(include="number")
        if not numeric_df.empty:
            summary.append("\nNumeric Column Summaries:")
            summary.append(numeric_df.describe().to_string())
        
        # Categorical summaries (value counts for low cardinality columns)
        categorical_df = df.select_dtypes(exclude="number")
        for col in categorical_df.columns:
            if df[col].nunique() < 20: # arbitrary limit for readability
                summary.append(f"\nTop values for '{col}':")
                summary.append(df[col].value_counts().head(10).to_string())
                
        # Sample data
        summary.append("\nSample Data (First 5 rows):")
        summary.append(df.head(5).to_string())
        
        # Calculate Analytics
        metrics = {
            "total_sales": 0.0,
            "average_sales": 0.0,
            "top_product": "N/A",
            "lowest_product": "N/A"
        }
        
        revenue_col = None
        for col in df.columns:
            if any(k in str(col).lower() for k in ["revenue", "sales", "total", "amount", "price"]):
                if pd.api.types.is_numeric_dtype(df[col]):
                    revenue_col = col
                    break
                    
        product_col = None
        for col in df.columns:
            if any(k in str(col).lower() for k in ["product", "item", "name", "category"]):
                product_col = col
                break
                
        if revenue_col:
            metrics["total_sales"] = float(df[revenue_col].sum())
            metrics["average_sales"] = float(df[revenue_col].mean())
            if product_col:
                product_sales = df.groupby(product_col)[revenue_col].sum()
                if not product_sales.empty:
                    metrics["top_product"] = str(product_sales.idxmax())
                    metrics["lowest_product"] = str(product_sales.idxmin())

        return {
            "parsed_text": "\n".join(summary),
            "metrics": metrics
        }

    except Exception as e:
        logger.error(f"Error parsing file {filename}: {str(e)}")
        raise ValueError(f"Failed to parse file: {str(e)}")
