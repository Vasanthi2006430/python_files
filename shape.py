class Shape:
    def __init__(self,color):
        self.color=color
    def fun1(self):
        print("color: ",self.color)
class Circle(Shape):
    def __init__(self,color,radius,area):
        self.color=color
        self.radius=radius
        self.area=area
    def fun2(self):
        print("color: ",self.color)
        print("radius: ",self.radius)
        print("area: ",self.area)
    def area(self):
        return 3.14*(self.radius**2)
class Rectangle(Shape):
    def __init__(self,color,length,width):
        self.color=color
        self.length=length
        self.width=width
    def fun3(self):
        print("color: ",self.color)
        print("length: ",self.length)
        print("width: ",self.width)
    def r_area(self):
        return self.length*self.width
obj=Rectangle("yellow",12,35)
obj.fun3()
obj.fun1()

        
