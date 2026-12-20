"""Capping outlier dan pembuatan fitur baru T3. Dipakai bersama oleh notebook dan aplikasi web."""
import pandas as pd

KOLOM_INPUT = ['Mode_of_Shipment', 'Cost_of_the_Product', 'Prior_purchases',
               'Product_importance', 'Discount_offered', 'Weight_in_gms']


def siapkan_fitur(X, batas_clip):
    X = pd.DataFrame(X)[KOLOM_INPUT].copy()
    for col, (bawah, atas) in batas_clip.items():
        X[col] = X[col].clip(lower=bawah, upper=atas)
    X['Net_Price'] = X['Cost_of_the_Product'] * (1 - X['Discount_offered'] / 100)
    X['Price_per_Gram'] = X['Cost_of_the_Product'] / X['Weight_in_gms']
    X['Is_High_Discount'] = (X['Discount_offered'] > 10).astype(int)
    return X
