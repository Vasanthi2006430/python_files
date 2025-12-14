class Student:
    def __init__(self,name,age,grade):
           self.name=name
           self.age=age
           self.grade=grade
    def display(self):
           print("name: ",self.name)
           print("age: ",self.age)
           print("grade: ",self.grade)
obj=Student("vasanthi","20","A")
obj.display()
