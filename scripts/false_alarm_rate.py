from itertools import combinations
from fractions import Fraction
import statistics
def p(n,m):
    N=n+m; bad=tot=0
    for new in combinations(range(N),m):
        old=[i for i in range(N) if i not in new]
        med=statistics.median(new); tot+=1
        bad+= med<old[0] or med>old[-1]
    return Fraction(bad,tot)
for n,m in [(5,1),(5,3),(5,5),(8,5),(10,5),(10,9)]: print(n,m,p(n,m),round(float(p(n,m)),4))
