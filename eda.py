import pandas as pd
df = pd.read_csv('data/transactions.csv', sep=',')
print(df.head())
print(df.describe())
print(df.info())

# Analyse de la cible
print(df['is_fraud'].value_counts())
