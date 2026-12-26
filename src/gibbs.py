# gibbs mutilation lolololololol



import numpy as np
from properties import get_species
from properties import nasa9_H
R = 8.314462618


def n_gas(nj):
    total = 0;
    for name in nj:
        if get_species(name)["phase"] == 0:
            total = total + nj[name]
    return total 



# Find the condensed phases
def get_condensed(nj):
    condensed = []
    for j in nj: 
        if get_species(j)["phase"] != 0:
            condensed.append(j)
    return condensed 



# greater loop over all species for elements 
def get_elements(nj):
    elements = []
    for j in nj:
        for i in get_species(j)["elements"]:
            if i not in elements:
                elements.append(i)
    return elements 



#return pi for each cell
def pi_cell(k, i, nj):
    total = 0
    for j in nj:
        a_kj = get_species(j)["elements"].get(k, 0)
        a_ij = get_species(j)["elements"].get(i, 0)
        if get_species(j)["phase"] == 0:
            total = total + a_kj * a_ij * nj[j]
    return total



#return delta n (condensed) for each cell (atom count in each cell)
def delta_n(k, j):
    a_kj = get_species(j)["elements"].get(k, 0)
    return a_kj



#return ln(n) for each cell (sum a_kj * n)
def ln_cell(k, nj):
    total = 0
    for j in nj:
        a_kj = get_species(j)["elements"].get(k, 0)
        if get_species(j)["phase"] == 0:
            total = total + a_kj * nj[j]
    return total 



#return ln(T) for each cell
def ln_T(T, k, nj):
    total = 0
    for j in nj:
        a_kj = get_species(j)["elements"].get(k, 0)
        if get_species(j)["phase"] == 0:
            total = total + a_kj * nj[j] * nasa9_H(j, T) / (R * T)
    return total



#retun the sum of ln(T) for each cell
def ln_T_sum(T, nj): 
    total = 0
    for j in nj:
        if get_species(j)["phase"] == 0:
            total = total + nj[j] * nasa9_H(j, T) / (R * T)
    return total



# build the matrix size and populate it with the sums to solve Ax = B 
# k is the rows element and i is the columns element
def build_matrix(T, nj, n, problem):    
    elements = get_elements(nj)
    condensed = get_condensed(nj)
    size = len(elements) + len(condensed) + 1
    if problem != "tp":
        size = size + 1 
    A = np.zeros((size, size))

    #equation 2.24  

    #pi block
    for row, k in enumerate(elements):
        for col, i in enumerate(elements):
            A[row, col] = pi_cell(k, i, nj)
    
    #delta n block 
    for row, k in enumerate(elements):
        for col, j in enumerate(condensed):
            A[row, col + len(elements)] = delta_n(k, j)

    #ln(n) col
    for row, k in enumerate(elements):
        A[row, len(elements) + len(condensed)] = ln_cell(k, nj)

    #ln(T) col
    if problem != "tp": 
        for row, k in enumerate(elements):
            A[row, len(elements) + len(condensed) + 1] = ln_T(T, k, nj)



    #equation 2.25 
    
    #pi block 
    for row, j in enumerate(condensed):
        for col, i in enumerate(elements):
            A[row + len(elements), col] = delta_n(i, j)
    
    #ln(T) col
    if problem != "tp":
        for row, j in enumerate(condensed):
            A[row + len(elements), len(elements) + len(condensed) + 1] = nasa9_H(j, T) / (R * T)



    #equation 2.26 

    #pi block 
    for col, i in enumerate(elements):
        A[len(elements) + len(condensed), col] = ln_cell(i, nj)

    #ln(n) cell
    A[len(elements) + len(condensed), len(elements) + len(condensed)] = n_gas(nj) - n

    #ln(T) col
    if problem != "tp":
        A[len(elements) + len(condensed), len(elements) + len(condensed) + 1] = ln_T_sum(T, nj)



    #equation 2.27 (for hp boundary condition)
    if problem == "hp":
        pass

    #equation 2.28 (for sp boundary condition)
    if problem == "sp":
        pass

    #return
    return A






nj = {"H2": 0.1/6, "O2": 0.1/6, "H2O": 0.1/6, "OH": 0.1/6, "H": 0.1/6, "O": 0.1/6}
print(build_matrix(3000, nj, 0.1, "tp"))
print(build_matrix(3000, nj, 0.1, "hp"))
