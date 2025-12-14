class Product:
    def __init__(self,id,name,price,quantity):
           self.id=id
           self.name=name
           self.price=price
           self.quantity=quantity
    def display(self):
            print("id: ",self.id)
            print("name: ",self.name)
            print("price: ",self.price)
            print("quantity: ",self.quantity)
obj=Product("508","glass",500,2)
obj.display()
