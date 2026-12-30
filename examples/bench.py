def square(n): return n*n
s=0
for i in range(10000000):
    s+=square(i%100)
print(s)
