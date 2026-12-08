import numpy as np

theta = np.deg2rad(15)
G = 79.5e9 #Skjuvmodul [Pa]
rho = 7850 #Densitet [kg/m^3]

m = 1758 #Bilens massa [kg]
b = 1.57 #Spårvidd [m]
h_tp = 0.61 #Höjd till tyngdpunkt [m]
h_rc = 0.29 #höjd till rollcentrum [m]
v = 59/3.6 #Hastighet i kurvan [m/s]
R = 65 #Kurvans radie [m]
phi_mål = np.deg2rad(2.5) #Målvinkel [rad]
g = 9.82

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

Ffa = Fha / np.cos(theta)
Ffb = Fhb = np.cos(theta)

delta_Fa = Ffa - Ffs #Kraftökning i ytterhjulet
print(delta_Fa) 

