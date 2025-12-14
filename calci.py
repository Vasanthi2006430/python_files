num1=int(input("give 1st number: "))
num2=int(input("give 2nd number: "))
operator=input("give operator: ")
x=num1+num2
y=num1-num2
a=num1*num2
b=num1/num2
if operator=="+":
    print(f"addition of two numbers is:{x}")
elif operator=="-":
    print(f"substraction of two numbers is:{y}")
elif operator=="*":
    print(f"multiplication of two numbers is:{a}")
elif operator=="/":
    print(f"division of two numbers is :{b}")
else:
    print("not valid")
print("code ended here")
