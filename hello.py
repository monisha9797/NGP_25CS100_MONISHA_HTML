x =100
print(x)
print(type(x))

x=y=z=300
print(x)
print(y)
print(z)

rno,stname,rank,mark="st-1","abc",1,98.89
print(rno)
print(stname)
print(rank)
print(mark)

res=lambda x: x + 100;
print(res(200))

res=list(map(lambda x: x+100,[10,20,30,40]))
print(res)
print("\n")

print(True and False )
print(True or False)

a=2
b=3
print(a^b)
print(a<<2)

lst=[10,20,30,40]
lst1= lst
for x in lst:
    lst1.append(x)
print(lst1)
print(lst)

print("hello ")