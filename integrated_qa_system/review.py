def fun():
    for i in range(3):
        yield i+int(4)

def fun1():
    for j in fun():
        yield j
    a = 4
    print(a)

for value in fun1():
    print(value)
