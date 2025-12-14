class Vehicle:
    def __init__(self,brand,model,year):
           self.brand=brand
           self.model=model
           self.year=year
    def fun1(self):
            print("brand: ",self.brand)
            print("model: ",self.model)
            print("year: ",self.year)
class Car(Vehicle):
    def __init__(self,brand,model,year):
          self.brand=brand
          self.model=model
          self.year=year
    def fun2(self):
          print("brand: ",self.brand)
          print("model: ",self.model)
          print("year: ",self.year)
obj=Car("toyoto","camry",2020)
obj.fun2()
obj.fun1()
