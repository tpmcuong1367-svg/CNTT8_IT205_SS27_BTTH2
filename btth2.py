from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, name):
        self.product_code = product_code
        self.name = name.upper().strip()
        self.__stock_quantity = 0

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @stock_quantity.setter
    def stock_quantity(self, value):
        self.__stock_quantity = value

    @staticmethod
    def validate_product_code(product_code):
        if len(product_code) != 10 or not product_code.isalnum():
            raise ValueError("Mã sản phẩm không hợp lệ!")
        return True

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name

    @abstractmethod
    def import_stock(self, quantity): pass

    @abstractmethod
    def export_stock(self, quantity): pass

    def __add__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity + other.stock_quantity
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity < other.stock_quantity
        return NotImplemented

class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, name, required_temperature):
        super().__init__(product_code, name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self.stock_quantity += quantity

    def export_stock(self, quantity):
        loss = quantity * 0.05
        self.stock_quantity -= (quantity + loss)
        return loss

    def apply_cooling_cost(self):
        return self.stock_quantity * 3000

class HazardousProduct(BaseProduct):
    def __init__(self, product_code, name, max_safety_limit):
        super().__init__(product_code, name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError("Vượt quá hạn mức an toàn.")
        self.stock_quantity += quantity

    def export_stock(self, quantity):
        self.stock_quantity -= quantity

class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, name, required_temperature, max_safety_limit):
        ColdStorageProduct.__init__(self, product_code, name, required_temperature)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError("Vượt quá hạn mức an toàn.")
        self.stock_quantity += quantity

    def export_stock(self, quantity):
        loss = ColdStorageProduct.export_stock(self, quantity)
        return loss

class FedExCarrier:
    def ship_package(self, product, quantity):
        product.export_stock(quantity)
        print(f"FedEx đã vận chuyển {quantity} đơn vị.")

def dispatch_to_carrier(carrier, product, quantity):
    if not hasattr(carrier, 'ship_package'):
        raise AttributeError("Đối tác không hợp lệ.")
    carrier.ship_package(product, quantity)

def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR =====")
        print("1. Đăng ký | 2. Thông tin/MRO | 3. Nhập/Xuất | 4. Chi phí | 5. Gộp/So sánh | 6. Vận chuyển | 7. Thoát")
        choice = input("Chọn: ")

        try:
            if choice == "1":
                t = input("Loại (1: Cold, 2: Hazardous, 3: Hybrid): ")
                code = input("Mã: ")
                BaseProduct.validate_product_code(code)
                name = input("Tên: ")
                if t == "1": acc = ColdStorageProduct(code, name, -20)
                elif t == "2": acc = HazardousProduct(code, name, 500)
                else: acc = HybridPremiumProduct(code, name, -70, 200)
                products.append(acc)
                current_product = acc
                print("Đăng ký thành công!")

            elif choice == "2":
                if current_product:
                    print(f"Loại: {type(current_product).__name__} | MRO: {[c.__name__ for c in type(current_product).mro()]}")
                else: print("Chưa chọn sản phẩm.")

            elif choice == "3":
                amt = float(input("Số lượng: "))
                if input("1. Nhập, 2. Xuất: ") == "1": current_product.import_stock(amt)
                else: print(f"Hao hụt: {current_product.export_stock(amt)}")

            elif choice == "6":
                carrier = FedExCarrier()
                dispatch_to_carrier(carrier, current_product, 10)
            
            elif choice == "7": break
        except Exception as e:
            print(f"Lỗi: {e}")

if __name__ == "__main__":
    main()