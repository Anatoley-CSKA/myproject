import pytest

from src.models import Category, CategoryIterator, LawnGrass, Product, Smartphone


@pytest.fixture(autouse=True)
def reset_counters():
    Category.category_count = 0
    Category.product_count = 0
    yield
    Category.category_count = 0
    Category.product_count = 0


@pytest.fixture
def product_iphone():
    return Product("iPhone 15", "Apple", 99999.99, 10)


@pytest.fixture
def product_galaxy():
    return Product("Galaxy S24", "Samsung", 89999.50, 5)


@pytest.fixture
def category(product_iphone):
    return Category("Смартфоны", "Телефоны", [product_iphone])


def test_product_init(product_iphone):
    assert product_iphone.name == "iPhone 15"
    assert product_iphone.price == 99999.99
    assert product_iphone.quantity == 10


def test_products_returns_string(category):
    assert isinstance(category.products, str)


def test_products_format(category):
    assert "iPhone 15, 99999.99 руб. Остаток: 10 шт." in category.products


def test_products_multiple(product_iphone, product_galaxy):
    cat = Category("Тест", "Описание", [product_iphone, product_galaxy])
    result = cat.products
    assert "iPhone 15" in result
    assert "Galaxy S24" in result


def test_products_empty():
    cat = Category("Пустая", "Описание", [])
    assert cat.products == ""


def test_products_is_private(category):
    with pytest.raises(AttributeError):
        _ = category.__products


def test_add_product(category, product_galaxy):
    before = category.products.count(chr(10))
    category.add_product(product_galaxy)
    after = category.products.count(chr(10))
    assert after > before


def test_add_product_increments_count(category, product_galaxy):
    assert Category.product_count == 1
    category.add_product(product_galaxy)
    assert Category.product_count == 2


def test_category_count_increments(product_iphone):
    assert Category.category_count == 0
    Category("A", "", [product_iphone])
    assert Category.category_count == 1


def test_new_product_creates_object():
    """new_product создаёт объект Product из словаря."""
    data = {
        "name": "iPhone 15",
        "description": "Смартфон Apple",
        "price": 99999.99,
        "quantity": 10,
    }
    product = Product.new_product(data)

    assert isinstance(product, Product)
    assert product.name == "iPhone 15"
    assert product.description == "Смартфон Apple"
    assert product.price == 99999.99
    assert product.quantity == 10


def test_new_product_converts_types():
    """new_product приводит price к float, quantity к int."""
    data = {
        "name": "Тест",
        "description": "Описание",
        "price": "199.99",
        "quantity": "5",
    }
    product = Product.new_product(data)

    assert isinstance(product.price, float)
    assert isinstance(product.quantity, int)


def test_new_product_with_category():
    """new_product работает с Category."""
    from src.models import Category

    data = {
        "name": "Товар",
        "description": "Описание",
        "price": 100.0,
        "quantity": 1,
    }
    product = Product.new_product(data)
    category = Category("Тест", "Описание", [product])

    assert "Товар" in category.products


def test_new_product_without_duplicates():
    """Новый товар создаётся, если дубликатов нет."""
    existing = [Product("Galaxy S24", "Samsung", 89999.5, 5)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }

    product = Product.new_product(data, existing)

    assert product.name == "iPhone 15"
    assert product.quantity == 10
    assert product.price == 99999.99
    assert len(existing) == 1  # не добавился автоматически


def test_new_product_merges_quantity():
    """Количество складывается при совпадении имени."""
    existing = [Product("iPhone 15", "Apple", 90000.0, 10)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 90000.0,
        "quantity": 5,
    }

    product = Product.new_product(data, existing)

    assert product.quantity == 15
    assert product is existing[0]


def test_new_product_picks_higher_price():
    """Выбирается более высокая цена."""
    existing = [Product("iPhone 15", "Apple", 90000.0, 10)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 5,
    }

    product = Product.new_product(data, existing)

    assert product.price == 99999.99


def test_new_product_keeps_higher_existing_price():
    """Если старая цена выше — остаётся она."""
    existing = [Product("iPhone 15", "Apple", 120000.0, 10)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 90000.0,
        "quantity": 5,
    }

    product = Product.new_product(data, existing)

    assert product.price == 120000.0


def test_new_product_empty_list():
    """Пустой список — создаётся новый товар."""
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }

    product = Product.new_product(data, [])

    assert product.name == "iPhone 15"
    assert product.quantity == 10


def test_new_product_none_list():
    """None вместо списка — создаётся новый товар."""
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }

    product = Product.new_product(data, None)

    assert product.name == "iPhone 15"


def test_price_getter(product_iphone):
    """Геттер возвращает цену."""
    assert product_iphone.price == 99999.99


def test_price_setter_valid(product_iphone):
    """Сеттер устанавливает корректную цену (повышение)."""
    product_iphone.price = 150000.0
    assert product_iphone.price == 150000.0


def test_price_setter_zero(product_iphone, capsys):
    """Нулевая цена — сообщение, цена не меняется."""
    product_iphone.price = 0
    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_negative(product_iphone, capsys):
    """Отрицательная цена — сообщение, цена не меняется."""
    product_iphone.price = -100
    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert product_iphone.price == 99999.99


def test_price_is_private(product_iphone):
    """Атрибут __price недоступен напрямую."""
    with pytest.raises(AttributeError):
        _ = product_iphone.__price


def test_price_setter_lower_confirmed(product_iphone, monkeypatch):
    """Понижение с подтверждением 'y' — цена меняется."""
    monkeypatch.setattr("builtins.input", lambda _: "y")
    product_iphone.price = 50000.0
    assert product_iphone.price == 50000.0


def test_price_setter_lower_cancelled(product_iphone, monkeypatch, capsys):
    """Понижение с отменой — цена не меняется."""
    monkeypatch.setattr("builtins.input", lambda _: "n")
    product_iphone.price = 50000.0

    captured = capsys.readouterr()
    assert "Понижение цены отменено" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_lower_random_answer(product_iphone, monkeypatch, capsys):
    """Любой ответ кроме 'y' — отмена."""
    monkeypatch.setattr("builtins.input", lambda _: "maybe")
    product_iphone.price = 50000.0

    captured = capsys.readouterr()
    assert "Понижение цены отменено" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_higher_no_input(product_iphone, monkeypatch):
    """Повышение цены — без input."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = 150000.0
    assert product_iphone.price == 150000.0


def test_price_setter_zero_no_input(product_iphone, monkeypatch, capsys):
    """Нулевая цена — без input, только сообщение."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = 0

    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert product_iphone.price == 99999.99


# ============================================================
# Тесты сеттера цены с подтверждением
# ============================================================

def test_price_setter_decrease_confirmed(product_iphone, monkeypatch):
    """Понижение с 'y' — цена меняется."""
    monkeypatch.setattr("builtins.input", lambda _: "y")
    product_iphone.price = 50000.0
    assert product_iphone.price == 50000.0


def test_price_setter_decrease_confirmed_uppercase(product_iphone, monkeypatch):
    """Понижение с 'Y' — тоже работает."""
    monkeypatch.setattr("builtins.input", lambda _: "Y")
    product_iphone.price = 50000.0
    assert product_iphone.price == 50000.0


def test_price_setter_decrease_confirmed_with_spaces(product_iphone, monkeypatch):
    """Понижение с ' y ' — работает (strip)."""
    monkeypatch.setattr("builtins.input", lambda _: "  y  ")
    product_iphone.price = 50000.0
    assert product_iphone.price == 50000.0


def test_price_setter_decrease_cancelled(product_iphone, monkeypatch, capsys):
    """Понижение с 'n' — отмена, цена не меняется."""
    monkeypatch.setattr("builtins.input", lambda _: "n")
    product_iphone.price = 50000.0

    captured = capsys.readouterr()
    assert "Понижение цены отменено" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_decrease_empty_answer(product_iphone, monkeypatch, capsys):
    """Пустой ответ — отмена."""
    monkeypatch.setattr("builtins.input", lambda _: "")
    product_iphone.price = 50000.0

    captured = capsys.readouterr()
    assert "Понижение цены отменено" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_decrease_random_answer(product_iphone, monkeypatch, capsys):
    """Случайный ответ — отмена."""
    monkeypatch.setattr("builtins.input", lambda _: "maybe")
    product_iphone.price = 50000.0

    captured = capsys.readouterr()
    assert "Понижение цены отменено" in captured.out
    assert product_iphone.price == 99999.99


def test_price_setter_equal_price_no_input(product_iphone, monkeypatch):
    """Равная цена — без input."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = 99999.99
    assert product_iphone.price == 99999.99


def test_price_setter_increase_no_input(product_iphone, monkeypatch):
    """Повышение — без input."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = 150000.0
    assert product_iphone.price == 150000.0


def test_price_setter_negative_no_input(product_iphone, monkeypatch, capsys):
    """Отрицательная цена — без input, только сообщение."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = -100

    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert product_iphone.price == 99999.99


# ============================================================
# Интеграционные тесты: new_product + сеттер
# ============================================================

def test_new_product_merges_price_via_setter(monkeypatch):
    """new_product использует сеттер — понижение цены подтверждается."""
    monkeypatch.setattr("builtins.input", lambda _: "y")

    existing = [Product("iPhone 15", "Apple", 120000.0, 10)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 90000.0,
        "quantity": 5,
    }

    product = Product.new_product(data, existing)

    # Цена должна остаться 120000 (max), сеттер не вызывается
    assert product.price == 120000.0
    assert product.quantity == 15


def test_new_product_picks_higher_without_input(monkeypatch):
    """Если новая цена выше — input не вызывается."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)

    existing = [Product("iPhone 15", "Apple", 90000.0, 10)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 5,
    }

    product = Product.new_product(data, existing)

    assert product.price == 99999.99
    assert product.quantity == 15


# ============================================================
# Тесты граничных случаев
# ============================================================

def test_price_setter_very_small_decrease(product_iphone, monkeypatch):
    """Понижение на копейку — тоже требует подтверждения."""
    monkeypatch.setattr("builtins.input", lambda _: "y")
    product_iphone.price = 99999.98
    assert product_iphone.price == 99999.98


def test_price_setter_very_small_increase(product_iphone, monkeypatch):
    """Повышение на копейку — без подтверждения."""
    def fail_input(_):
        raise AssertionError("input не должен вызываться")

    monkeypatch.setattr("builtins.input", fail_input)
    product_iphone.price = 100000.0
    assert product_iphone.price == 100000.0


def test_new_product_empty_existing_list():
    """Пустой список existing — создаётся новый товар."""
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }
    product = Product.new_product(data, [])
    assert product.name == "iPhone 15"
    assert product.quantity == 10


def test_new_product_none_existing():
    """None вместо списка — создаётся новый товар."""
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }
    product = Product.new_product(data, None)
    assert product.name == "iPhone 15"


def test_new_product_different_names_no_merge():
    """Разные имена — не объединяются."""
    existing = [Product("Galaxy S24", "Samsung", 89999.5, 5)]
    data = {
        "name": "iPhone 15",
        "description": "Apple",
        "price": 99999.99,
        "quantity": 10,
    }
    product = Product.new_product(data, existing)
    assert product.name == "iPhone 15"
    assert existing[0].quantity == 5  # не изменился


# ============================================================
# Тесты для Product.__add__
# ============================================================

def test_add_products_returns_total_stock_value():
    """a + b = price_a * qty_a + price_b * qty_b."""
    a = Product("Товар A", "Описание", 100, 10)
    b = Product("Товар B", "Описание", 200, 2)
    assert a + b == 1400


def test_add_returns_number():
    """Результат — число, а не новый Product."""
    a = Product("Товар A", "Описание", 100, 10)
    b = Product("Товар B", "Описание", 200, 2)
    result = a + b
    assert isinstance(result, (int, float))
    assert not isinstance(result, Product)


def test_add_with_zero_quantity():
    """Товар с нулевым остатком не добавляет стоимости."""
    a = Product("Товар A", "Описание", 100, 10)
    b = Product("Товар B", "Описание", 200, 0)
    assert a + b == 1000


def test_add_same_product():
    """a + a = 2 * price * qty."""
    a = Product("Товар A", "Описание", 100, 10)
    assert a + a == 2000


def test_add_with_non_product_raises_type_error():
    """Сложение Product с не-Product вызывает TypeError."""
    a = Product("Товар A", "Описание", 100, 10)
    with pytest.raises(TypeError):
        a + "строка"
    with pytest.raises(TypeError):
        a + 42


# ============================================================
# Тесты для CategoryIterator
# ============================================================

def test_category_iterator_returns_products():
    """Итератор возвращает товары категории по одному."""
    p1 = Product("Яблоко", "Свежее", 80, 15)
    p2 = Product("Груша", "Спелая", 120, 8)
    cat = Category("Фрукты", "Свежие", [p1, p2])

    result = list(CategoryIterator(cat))

    assert result == [p1, p2]


def test_category_iterator_empty_category():
    """Итератор по пустой категории сразу завершается."""
    cat = Category("Пусто", "Нет товаров", [])
    assert list(CategoryIterator(cat)) == []


def test_category_iterator_is_iterable():
    """Итератор можно использовать в for."""
    p1 = Product("Яблоко", "Свежее", 80, 15)
    p2 = Product("Груша", "Спелая", 120, 8)
    cat = Category("Фрукты", "Свежие", [p1, p2])

    names = [product.name for product in CategoryIterator(cat)]

    assert names == ["Яблоко", "Груша"]


def test_category_iterator_does_not_modify_category():
    """Перебор не меняет список товаров категории."""
    p1 = Product("Яблоко", "Свежее", 80, 15)
    cat = Category("Фрукты", "Свежие", [p1])

    list(CategoryIterator(cat))
    list(CategoryIterator(cat))

    assert len(cat.products_list) == 1


def test_category_iterator_stops_iteration():
    """После StopIteration итератор продолжает бросать StopIteration."""
    cat = Category("Фрукты", "Свежие", [Product("Яблоко", "Свежее", 80, 15)])
    iterator = CategoryIterator(cat)

    assert next(iterator) is not None
    with pytest.raises(StopIteration):
        next(iterator)
    with pytest.raises(StopIteration):
        next(iterator)


def test_category_str_returns_total_quantity():
    """__str__ категории — общее количество всех товаров."""
    p1 = Product("Яблоко", "Свежее", 80, 15)
    p2 = Product("Груша", "Спелая", 120, 8)
    cat = Category("Фрукты", "Свежие", [p1, p2])
    assert str(cat) == "Фрукты, количество продуктов: 23 шт."


def test_category_str_empty():
    """__str__ пустой категории — 0 шт."""
    cat = Category("Пусто", "Нет товаров", [])
    assert str(cat) == "Пусто, количество продуктов: 0 шт."


# ============================================================
# Новая функциональность: Smartphone и LawnGrass
# ============================================================

def test_smartphone_is_product():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    assert isinstance(phone, Product)
    assert isinstance(phone, Smartphone)


def test_lawn_grass_is_product():
    grass = LawnGrass("Газонная трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    assert isinstance(grass, Product)
    assert isinstance(grass, LawnGrass)


def test_smartphone_not_lawn_grass():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    assert not isinstance(phone, LawnGrass)


def test_lawn_grass_not_smartphone():
    grass = LawnGrass("Газонная трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    assert not isinstance(grass, Smartphone)


def test_issubclass_smartphone_product():
    assert issubclass(Smartphone, Product)


def test_issubclass_lawn_grass_product():
    assert issubclass(LawnGrass, Product)


def test_smartphone_fields():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    assert phone.name == "Galaxy S24"
    assert phone.price == 79999
    assert phone.quantity == 2
    assert phone.efficiency == 95
    assert phone.model == "S24"
    assert phone.memory == 256
    assert phone.color == "black"


def test_lawn_grass_fields():
    grass = LawnGrass("Газонная трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    assert grass.name == "Газонная трава"
    assert grass.price == 1500
    assert grass.quantity == 10
    assert grass.country == "Россия"
    assert grass.germination_period == 14
    assert grass.color == "green"


def test_smartphone_str():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    s = str(phone)
    assert "Galaxy S24" in s
    assert "Производительность: 95" in s
    assert "Модель: S24" in s
    assert "Память: 256 ГБ" in s
    assert "Цвет: black" in s


def test_lawn_grass_str():
    grass = LawnGrass("Газонная трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    s = str(grass)
    assert "Газонная трава" in s
    assert "Страна: Россия" in s
    assert "Срок прорастания: 14 дн." in s
    assert "Цвет: green" in s


# ============================================================
# __add__: только одинаковые классы
# ============================================================

def test_add_smartphone_smartphone():
    p1 = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    p2 = Smartphone("iPhone 15", "Новый", 90000, 1, 98, "15", 128, "white")
    assert p1 + p2 == 79999 * 2 + 90000 * 1


def test_add_lawn_grass_lawn_grass():
    g1 = LawnGrass("Трава 1", "Для дачи", 1500, 10, "Россия", 14, "green")
    g2 = LawnGrass("Трава 2", "Для дачи", 2000, 5, "Россия", 10, "green")
    assert g1 + g2 == 1500 * 10 + 2000 * 5


def test_add_smartphone_lawn_grass_raises_type_error():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    grass = LawnGrass("Трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    with pytest.raises(TypeError):
        phone + grass


def test_add_lawn_grass_smartphone_raises_type_error():
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    grass = LawnGrass("Трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    with pytest.raises(TypeError):
        grass + phone


def test_add_product_smartphone_raises_type_error():
    p = Product("Яблоко", "Свежее", 80, 15)
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    with pytest.raises(TypeError):
        p + phone


def test_add_product_lawn_grass_raises_type_error():
    p = Product("Яблоко", "Свежее", 80, 15)
    grass = LawnGrass("Трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    with pytest.raises(TypeError):
        p + grass


# ============================================================
# add_product: принимает наследников, отклоняет остальное
# ============================================================

def test_add_product_accepts_smartphone(category):
    phone = Smartphone("Galaxy S24", "Флагман", 79999, 2, 95, "S24", 256, "black")
    category.add_product(phone)
    assert phone in category.products_list


def test_add_product_accepts_lawn_grass(category):
    grass = LawnGrass("Трава", "Для дачи", 1500, 10, "Россия", 14, "green")
    category.add_product(grass)
    assert grass in category.products_list


def test_add_product_accepts_heirs_and_counts(category):
    before = Category.product_count
    phone = Smartphone(
        "S24", "Флагман", 79999, 2, 95, "S24", 256, "black"
    )
    grass = LawnGrass(
        "Трава", "Для дачи", 1500, 10, "Россия", 14, "green"
    )
    category.add_product(phone)
    category.add_product(grass)
    assert Category.product_count == before + 2


@pytest.mark.parametrize(
    "bad",
    ["строка", 123, 45.6, {"name": "x"}, ["a"], object(), None, True],
)
def test_add_product_rejects_non_product(category, bad):
    with pytest.raises(TypeError):
        category.add_product(bad)


def test_add_product_does_not_change_list_on_error(category):
    before_len = len(category.products_list)
    with pytest.raises(TypeError):
        category.add_product("строка")
    assert len(category.products_list) == before_len


def test_add_product_does_not_increment_count_on_error(category):
    before = Category.product_count
    with pytest.raises(TypeError):
        category.add_product("строка")
    assert Category.product_count == before
