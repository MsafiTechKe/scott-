
# optional script to (re)seed the DB
from app import db, Product
db.create_all()
print("Clearing products...")
Product.query.delete()
samples = [
    {"title":"Robo Helper","description":"Smart home robot","image_url":"https://i.imgur.com/E3r7VQ1.jpeg","price":"199.99"},
    {"title":"Industrial Bot","description":"Heavy duty industrial robot","image_url":"https://i.imgur.com/3ZQ3vfm.jpeg","price":"2499.00"},
]
for p in samples:
    prod = Product(title=p['title'], description=p['description'], image_url=p['image_url'], price=p['price'])
    db.session.add(prod)
db.session.commit()
print("Seeded.")
