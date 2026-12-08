import numpy as np
m = 1500
b = 1.6
h_tp = 0.55
h_rc = 0.1
v = 60/3.6
R = 100
theta = np.deg2rad(15)
g = 9.81






Fh = m*g/4
Ffs = Fh/np.cos(theta)
Fc = (m*v**2)/R

'''Fhb = ((m*g*b/2)-Fc*h_rc)/b
Fha = m*g-Fhb
Fhb =  Fhb/2
Fha = Fha / 2
print(Fha, Fhb)'''

a = np.array([[1, 1],
            [-b/2, b/2]])
b = np.array([m*g, -1*Fc*h_rc - Fc*(h_tp-h_rc)])
sol = np.linalg.solve(a, b)
print(sol)
Fha = sol[0]/2
Fhb = sol[1]/2
print(Fha, Fhb)