import pandas as pd


def main():
    #1. load data from source.csv
    df = pd.read_csv("source.csv")
    
    #2. convert datetime column
    df["Datetime"] = pd.to_datetime(df["Datetime"])
    df["Datetime"] = df["Datetime"] + pd.Timedelta(hours=6)
    
    #3. Adjust prices for purity
    purity_factor = df["Purity"].map({"Pure": 1.0, "Impure": 0.75}).fillna(1.0)
    df["AdjPrice"] = df["Price"] * purity_factor
    
    #4. Extract Product A reference prices
    product_a_prices = (
        df[df["Name"] == "Product A"][["Datetime", "AdjPrice"]]
        .rename(columns={"AdjPrice": "AdjPrice_Aref"})
    )
    
    # Merge Product A prices onto full dataset
    df = df.merge(product_a_prices, on="Datetime", how="left")
    
    #5. Calculate Total
    df["Total"] = pd.NA
    
    # Filters
    is_A = df["Name"] == "Product A"
    is_B = df["Name"] == "Product B"
    
    # Product A -> outright = Amount * adjusted price
    df.loc[is_A, "Total"] = df.loc[is_A, "Amount"] * df.loc[is_A, "AdjPrice"]
    
    # Product B -> diff = Amount * (AdjPrice_B - AdjPrice_A_at_same_timestamp)
    df.loc[is_B, "Total"] = df.loc[is_B, "Amount"] * (
        df.loc[is_B, "AdjPrice"] - df.loc[is_B, "AdjPrice_Aref"]
    )
    
    #6. Cleanup
    df = df.drop(columns=["AdjPrice", "AdjPrice_Aref"])
    
    #7. Save final output
    df.to_csv("result.csv", index=False)
    print("result.csv created successfully!")
    
    
    
if __name__ == "__main__":
    main()