class Person:
    def __init__(self,name,age):
           self.name=name
           self.age=age
    def fun1(self):
           print("name: ",self.name)
           print("age: ",self.age)
class Student(Person):
    def __init__(self,name,age,roll_no,cource):
            self.name=name
            self.age=age
            self.roll_no=roll_no
            self.cource=cource
    def fun2(self):
            print("name: ",self.name)
            print("age: ",self.age)
            print("roll_no: ",self.roll_no)
            print("cource: ",self.cource)
obj=Student("vasanthi",20,508,"cse")
obj.fun1()
obj.fun2()
