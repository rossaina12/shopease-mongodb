import pandas as pd
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["shopease_kaggle"]

# Charger les CSV
customers = pd.read_csv("olist_customers_dataset (1).csv")
orders = pd.read_csv("olist_orders_dataset (1).csv")
order_items = pd.read_csv("olist_order_items_dataset (1).csv")
products = pd.read_csv("olist_products_dataset (1).csv")
reviews = pd.read_csv("olist_order_reviews_dataset (1).csv")
categories = pd.read_csv("product_category_name_translation (1).csv")

# Nettoyage simple
customers = customers.fillna("")
orders = orders.fillna("")
order_items = order_items.fillna("")
products = products.fillna("")
reviews = reviews.fillna("")
categories = categories.fillna("")

# Vider les anciennes collections
db.customers.delete_many({})
db.orders.delete_many({})
db.order_items.delete_many({})
db.products.delete_many({})
db.reviews.delete_many({})
db.categories.delete_many({})

# Importer dans MongoDB
db.customers.insert_many(customers.to_dict("records"))
db.orders.insert_many(orders.to_dict("records"))
db.order_items.insert_many(order_items.to_dict("records"))
db.products.insert_many(products.to_dict("records"))
db.reviews.insert_many(reviews.to_dict("records"))
db.categories.insert_many(categories.to_dict("records"))

print("Dataset Kaggle importé avec succès dans MongoDB !")