class Rectangle:
    def __init__(self,length,width):
           self.length=length
           self.width=width
    def area(self):
            area=self.length*self.width
            print("area: ",area)
    def perimeter(self):
           perimeter=2*self.length*self.width
           print("perimeter: ",perimeter)
     def display_info(self):
            print("length: ",self.length)
            print("width: ",self.width)
            print("area: ",area)
            print("perimeter: ",perimeter)
obj=Rectangle("2","3")
obj.display_info()
