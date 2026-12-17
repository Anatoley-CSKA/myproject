from src.models import Category, LawnGrass, Product, Smartphone

p = Product("Яблоко", "Свежее", 80, 15)
phone = Smartphone(
    name="Galaxy S24",
    description="Флагман",
    price=79999,
    quantity=2,
    efficiency=95,
    model="S24",
    memory=256,
    color="black",
)
grass = LawnGrass(
    name="Газонная трава",
    description="Для дачи",
    price=1500,
    quantity=10,
    country="Россия",
    germination_period=14,
    color="green",
)

cat = Category("Смешанная", "Разное", [p, phone, grass])

print(p)
print(phone)
print(grass)
print(cat)
