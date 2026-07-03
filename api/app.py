from flask import Flask, jsonify, request
from pymongo import MongoClient
from bson.json_util import dumps
import json

app = Flask(__name__)

client = MongoClient("mongodb://localhost:27017/")
db = client["shopease_kaggle"]


def parse(data):
    return json.loads(dumps(data))


@app.route("/")
def home():
    return jsonify({
        "message": "API ShopEase Kaggle Olist fonctionne",
        "database": "shopease_kaggle",
        "routes": [
            "/stats",
            "/products",
            "/products/category/<category_name>",
            "/categories/distribution",
            "/orders",
            "/orders/status/<status>",
            "/orders/count-by-status",
            "/orders/delivery-delays",
            "/customers/<customer_id>/orders",
            "/customers/loyalty",
            "/reviews",
            "/reviews/score-distribution",
            "/reviews/positive",
            "/orders/revenue",
            "/products/top-sold",
            "/sellers/top",
            "/sales/monthly"
        ]
    })


@app.route("/stats")
def stats():
    return jsonify({
        "products": db.products.count_documents({}),
        "orders": db.orders.count_documents({}),
        "order_items": db.order_items.count_documents({}),
        "customers": db.customers.count_documents({}),
        "reviews": db.reviews.count_documents({}),
        "categories": db.categories.count_documents({})
    })


@app.route("/products")
def get_products():
    result = db.products.find().limit(50)
    return jsonify(parse(list(result)))


@app.route("/products/category/<category_name>")
def products_by_category(category_name):
    result = db.products.find({
        "product_category_name": category_name
    }).limit(50)
    return jsonify(parse(list(result)))


@app.route("/categories/distribution")
def categories_distribution():
    pipeline = [
        {
            "$group": {
                "_id": "$product_category_name",
                "nb_products": {"$sum": 1}
            }
        },
        {"$sort": {"nb_products": -1}},
        {"$limit": 20}
    ]

    result = db.products.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/orders")
def get_orders():
    result = db.orders.find().limit(50)
    return jsonify(parse(list(result)))


@app.route("/orders/status/<status>")
def orders_by_status(status):
    result = db.orders.find({
        "order_status": status
    }).limit(100)
    return jsonify(parse(list(result)))


@app.route("/orders/count-by-status")
def orders_count_by_status():
    pipeline = [
        {
            "$group": {
                "_id": "$order_status",
                "nb_orders": {"$sum": 1}
            }
        },
        {"$sort": {"nb_orders": -1}}
    ]

    result = db.orders.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/orders/delivery-delays")
def delivery_delays():
    """
    Calcule, sur TOUTE la collection orders (pas un échantillon limité),
    le délai réel de livraison et l'écart entre date estimée et date
    réelle de livraison, en jours. Utilisé pour les histogrammes
    Streamlit afin d'avoir une distribution représentative.
    """
    pipeline = [
        {
            "$match": {
                "order_purchase_timestamp": {"$nin": ["", None]},
                "order_delivered_customer_date": {"$nin": ["", None]},
                "order_estimated_delivery_date": {"$nin": ["", None]}
            }
        },
        {
            "$addFields": {
                "purchase_date": {
                    "$dateFromString": {
                        "dateString": "$order_purchase_timestamp",
                        "onError": None
                    }
                },
                "delivered_date": {
                    "$dateFromString": {
                        "dateString": "$order_delivered_customer_date",
                        "onError": None
                    }
                },
                "estimated_date": {
                    "$dateFromString": {
                        "dateString": "$order_estimated_delivery_date",
                        "onError": None
                    }
                }
            }
        },
        {
            "$match": {
                "purchase_date": {"$ne": None},
                "delivered_date": {"$ne": None},
                "estimated_date": {"$ne": None}
            }
        },
        {
            "$project": {
                "_id": 0,
                "delai_livraison_jours": {
                    "$divide": [
                        {"$subtract": ["$delivered_date", "$purchase_date"]},
                        1000 * 60 * 60 * 24
                    ]
                },
                "ecart_estimation_jours": {
                    "$divide": [
                        {"$subtract": ["$estimated_date", "$delivered_date"]},
                        1000 * 60 * 60 * 24
                    ]
                }
            }
        },
        {
            "$match": {
                "delai_livraison_jours": {"$gte": 0, "$lt": 60}
            }
        },
        {"$limit": 20000}
    ]

    result = db.orders.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/customers/<customer_id>/orders")
def customer_orders(customer_id):
    customer = db.customers.find_one({
        "customer_id": customer_id
    })

    if not customer:
        return jsonify({"error": "Client introuvable"}), 404

    customer_unique_id = customer["customer_unique_id"]

    customers_same_user = db.customers.find({
        "customer_unique_id": customer_unique_id
    })

    customer_ids = [c["customer_id"] for c in customers_same_user]

    result = db.orders.find({
        "customer_id": {"$in": customer_ids}
    }).sort("order_purchase_timestamp", -1)

    return jsonify(parse(list(result)))


@app.route("/customers/loyalty")
def customers_loyalty():
    result = db.customers_loyalty_cache.find().sort("total_spent", -1).limit(20)
    return jsonify(parse(list(result)))
    """
    Version optimisée : part de order_items (le plus petit point d'entrée
    utile) au lieu de customers, pour éviter le double $lookup +
    $unwind imbriqué qui provoquait un timeout sur un gros dataset.
    Nécessite les index suivants pour être rapide :
        db.orders.createIndex({ order_id: 1 })
        db.orders.createIndex({ customer_id: 1 })
        db.order_items.createIndex({ order_id: 1 })
        db.customers.createIndex({ customer_id: 1 })
        db.customers.createIndex({ customer_unique_id: 1 })
    """
    pipeline = [
        {
            "$lookup": {
                "from": "orders",
                "localField": "order_id",
                "foreignField": "order_id",
                "as": "order"
            }
        },
        {"$unwind": "$order"},
        {
            "$lookup": {
                "from": "customers",
                "localField": "order.customer_id",
                "foreignField": "customer_id",
                "as": "customer"
            }
        },
        {"$unwind": "$customer"},
        {
            "$group": {
                "_id": "$customer.customer_unique_id",
                "nb_orders": {"$addToSet": "$order_id"},
                "total_spent": {"$sum": "$price"}
            }
        },
        {
            "$project": {
                "nb_orders": {"$size": "$nb_orders"},
                "total_spent": {"$round": ["$total_spent", 2]}
            }
        },
        {"$sort": {"total_spent": -1}},
        {"$limit": 20}
    ]

    result = db.order_items.aggregate(pipeline, allowDiskUse=True)
    return jsonify(parse(list(result)))


@app.route("/reviews")
def get_reviews():
    result = db.reviews.find().limit(50)
    return jsonify(parse(list(result)))


@app.route("/reviews/score-distribution")
def reviews_score_distribution():
    pipeline = [
        {
            "$group": {
                "_id": "$review_score",
                "nb_reviews": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    result = db.reviews.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/reviews/positive")
def positive_reviews():
    result = db.reviews.find({
        "review_score": {"$gte": 4}
    }).limit(100)

    return jsonify(parse(list(result)))


@app.route("/orders/revenue")
def total_revenue():
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_revenue": {"$sum": "$price"},
                "total_freight": {"$sum": "$freight_value"},
                "nb_items": {"$sum": 1}
            }
        },
        {
            "$project": {
                "_id": 0,
                "total_revenue": {"$round": ["$total_revenue", 2]},
                "total_freight": {"$round": ["$total_freight", 2]},
                "nb_items": 1
            }
        }
    ]

    result = db.order_items.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/products/top-sold")
def top_sold_products():
    pipeline = [
        {
            "$group": {
                "_id": "$product_id",
                "nb_sales": {"$sum": 1},
                "total_revenue": {"$sum": "$price"}
            }
        },
        {"$sort": {"nb_sales": -1}},
        {"$limit": 20},
        {
            "$lookup": {
                "from": "products",
                "localField": "_id",
                "foreignField": "product_id",
                "as": "product"
            }
        },
        {"$unwind": "$product"},
        {
            "$project": {
                "product_id": "$_id",
                "category": "$product.product_category_name",
                "nb_sales": 1,
                "total_revenue": {"$round": ["$total_revenue", 2]}
            }
        }
    ]

    result = db.order_items.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/sellers/top")
def top_sellers():
    pipeline = [
        {
            "$group": {
                "_id": "$seller_id",
                "nb_sales": {"$sum": 1},
                "total_revenue": {"$sum": "$price"}
            }
        },
        {"$sort": {"total_revenue": -1}},
        {"$limit": 20},
        {
            "$project": {
                "seller_id": "$_id",
                "nb_sales": 1,
                "total_revenue": {"$round": ["$total_revenue", 2]}
            }
        }
    ]

    result = db.order_items.aggregate(pipeline)
    return jsonify(parse(list(result)))


@app.route("/sales/monthly")
def monthly_sales():
    pipeline = [
        {
            "$match": {
                "order_purchase_timestamp": {"$ne": ""}
            }
        },
        {
            "$addFields": {
                "purchase_date": {
                    "$dateFromString": {
                        "dateString": "$order_purchase_timestamp"
                    }
                }
            }
        },
        {
            "$group": {
                "_id": {
                    "year": {"$year": "$purchase_date"},
                    "month": {"$month": "$purchase_date"}
                },
                "nb_orders": {"$sum": 1}
            }
        },
        {"$sort": {"_id.year": 1, "_id.month": 1}}
    ]

    result = db.orders.aggregate(pipeline)
    return jsonify(parse(list(result)))


if __name__ == "__main__":
    app.run(debug=True, port=5000)                                                                                      