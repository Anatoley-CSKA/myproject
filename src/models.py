"""Модели для интернет-магазина: Product, Category, Smartphone, LawnGrass."""
from typing import Any, Dict, List, Optional


class Product:
    """Товар в интернет-магазине."""

    name: str
    description: str
    __price: float
    quantity: int

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
    ) -> None:
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    def __str__(self) -> str:
        return f"{self.name}, {self.price} руб. Остаток: {self.quantity} шт."

    __repr__ = __str__

    def __add__(self, other: "Product") -> float:
        if type(self) is not type(other):
            raise TypeError(
                f"Нельзя сложить {type(self).__name__} и {type(other).__name__}"
            )
        return self.price * self.quantity + other.price * other.quantity

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return
        if new_price < self.__price:
            answer = input(
                f"Новая цена {new_price} ниже текущей {self.__price}. "
                "Понизить цену? (y/n): "
            )
            if answer.strip().lower() != "y":
                print("Понижение цены отменено")
                return
        self.__price = new_price

    @classmethod
    def new_product(
        cls,
        product_data: Dict[str, Any],
        existing_products: Optional[List["Product"]] = None,
    ) -> "Product":
        name = product_data["name"]
        description = product_data["description"]
        price = float(product_data["price"])
        quantity = int(product_data["quantity"])

        if existing_products:
            for existing in existing_products:
                if existing.name == name:
                    existing.quantity += quantity
                    existing.price = max(existing.price, price)
                    return existing

        return cls(
            name=name,
            description=description,
            price=price,
            quantity=quantity,
        )


class Smartphone(Product):
    """Смартфон — наследник Product."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color

    def __str__(self) -> str:
        return (
            f"{super().__str__()} "
            f"Производительность: {self.efficiency}, "
            f"Модель: {self.model}, "
            f"Память: {self.memory} ГБ, "
            f"Цвет: {self.color}"
        )

    __repr__ = __str__


class LawnGrass(Product):
    """Газонная трава — наследник Product."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color

    def __str__(self) -> str:
        return (
            f"{super().__str__()} "
            f"Страна: {self.country}, "
            f"Срок прорастания: {self.germination_period} дн., "
            f"Цвет: {self.color}"
        )

    __repr__ = __str__


class Category:
    """Категория товаров."""

    category_count: int = 0
    product_count: int = 0

    name: str
    description: str
    __products: List[Product]

    def __init__(
        self,
        name: str,
        description: str,
        products: List[Product],
    ) -> None:
        self.name = name
        self.description = description
        self.__products = list(products)
        Category.category_count += 1
        Category.product_count += len(self.__products)

    def __str__(self) -> str:
        total_quantity = sum(product.quantity for product in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    def add_product(self, product: Product) -> None:
        if not isinstance(product, Product):
            raise TypeError(
                f"Нельзя добавить объект типа {type(product).__name__}: "
                "в категорию можно добавлять только Product и его наследников"
            )
        if not issubclass(type(product), Product):
            raise TypeError(
                f"Класс {type(product).__name__} не является наследником Product"
            )
        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        return "\n".join(str(p) for p in self.__products)

    @property
    def products_list(self) -> List[Product]:
        """Список товаров категории (объекты Product)."""
        return list(self.__products)


class CategoryIterator:
    """Итератор для перебора товаров одной категории."""

    def __init__(self, category: Category) -> None:
        self._products = category.products_list
        self._index = 0

    def __iter__(self) -> "CategoryIterator":
        return self

    def __next__(self) -> Product:
        if self._index >= len(self._products):
            raise StopIteration
        product = self._products[self._index]
        self._index += 1
        return product


# === Проверка ===
if __name__ == "__main__":
    # Обычные товары — объекты Product
    p1 = Product("Яблоко", "Свежее", 80, 15)
    p2 = Product("Груша", "Спелая", 120, 8)

    # Наследники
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

    # Категория со смешанными товарами
    cat = Category("Фрукты", "Свежие фрукты", [p1, p2])
    cat.add_product(Product("Апельсин", "Сочный", 90, 20))
    cat.add_product(phone)
    cat.add_product(grass)

    print(p1)
    print(phone)
    print(grass)
    print(cat)
    print(cat.products)
    print("--- Итерация ---")
    for product in CategoryIterator(cat):
        print(product)

    # Проверка __add__
    print("--- Сложение ---")
    print("phone + grass =", phone + grass)   # 79999*2 + 1500*10 = 174998
    print("p1 + p2 =", p1 + p2)                # 80*15 + 120*8 = 2160

    # Проверка наследования
    print("--- isinstance / issubclass ---")
    print(isinstance(phone, Product))          # True
    print(isinstance(phone, Smartphone))       # True
    print(isinstance(grass, Product))          # True
    print(isinstance(grass, Smartphone))       # False
    print(issubclass(Smartphone, Product))     # True
    print(issubclass(LawnGrass, Product))      # True

    # Счётчики Category работают как раньше
    print("--- Счётчики ---")
    print("category_count:", Category.category_count)   # 1
    print("product_count:", Category.product_count)     # 5
