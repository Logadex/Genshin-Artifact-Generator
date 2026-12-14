from _legacy.Objects import Artifact
from time import time

START_TIME = time()

N = 15000

text = ""
for i in range(N):
    x = Artifact()
    text += str(x) + "\n"
    
print(text)

END_TIME = time()
print("Time taken by function: %f seconds" % (END_TIME - START_TIME))

