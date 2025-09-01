import requests
import pandas as pd
import numpy as np
import time
import matplotlib.pyplot as plt
from sqlalchemy import create_engine



# Database connection (MS SQL)
mssql_engine = create_engine(
    "mssql+pyodbc:///?odbc_connect="
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=;"
    "Database=Covid_Data;"
    "Trusted_Connection=yes;"
)



# Convert CSV File To Dataframe
df = pd.read_csv("covid_cases.csv")
# TRANSFORMATION -------------------
df['Date_reported'] = pd.to_datetime(df['Date_reported'])
df["Date_reported"] = df["Date_reported"].dt.strftime('%d-%m-%Y')

df = df.drop_duplicates(subset=["Date_reported","Country_code"])
df= df[df["New_cases"]!=0]
df = df[df["New_deaths"]!=0]
df["case_per_death_ratio"]=df.apply(lambda row:round(row["New_cases"]/row["New_deaths"],2) ,axis=1)
df["pandemic_situation"]= df.apply(lambda row: ( "FATAL" if row["case_per_death_ratio"] > 50 else "MILD") ,axis=1)
df["spread_intensity"] = df.apply(lambda row: "HIGH" if row["Cumulative_cases"] > 10000 else "LOW", axis=1)
df=df.sort_values(by="Date_reported",ascending=False)
df=df.drop_duplicates(subset=["Country"])
df = df.sort_values(by="Cumulative_cases",ascending=False)
df["fatality_ratio"] = df.apply(lambda row: round(((row["Cumulative_deaths"] / row["Cumulative_cases"])*100),2),axis=1)
df.to_csv("results.csv")
plt.bar(df["Country"],df["fatality_ratio"],color="Red")
plt.title("Covid 19 Fatality Ratios")
plt.xlabel("Country")
plt.ylabel("Fatality Ratio")
plt.show()
df=df.head(50)

#Load Into SQL
df.to_sql(name="covid_data",con=mssql_engine,if_exists="replace",index=False)
# VERIFY -------------------
with mssql_engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM covid_data"))
    print("Final row count in DB:", result.scalar())