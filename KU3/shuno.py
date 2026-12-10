import numpy as np
import matplotlib.pyplot as plt
theta = np.deg2rad(15)
G = 79.5e9 #Skjuvmodul [Pa]
rho = 7850 #Densitet [kg/m^3]
tau_t = 860e6
m = 1758 #Bilens massa [kg]
b = 1.57 #Spårvidd [m]
h_tp = 0.61 #Höjd till tyngdpunkt [m]
h_rc = 0.29 #höjd till rollcentrum [m]
v = 59/3.6 #Hastighet i kurvan [m/s]
R = 65 #Kurvans radie [m]
phi_mål = np.deg2rad(2.5) #Målvinkel [rad]
phi_max = np.deg2rad(2.25)
phi_min = np.deg2rad(2.75)
g = 9.82

Fh = m*g/4
Ffs = Fh/np.cos(theta)
Fc = (m*v**2)/R



a = np.array([[1, 1],
            [-b/2, b/2]])
B = np.array([m*g, -1*Fc*h_rc - Fc*(h_tp-h_rc)])
sol = np.linalg.solve(a, B)
print(sol)
Fha = sol[0]/2
Fhb = sol[1]/2
print(Fha, Fhb)

#Ffa = Fha / np.cos(theta)
#Ffb = Fhb / np.cos(theta)

#delta_Fa = Ffa - Ffs #Kraftökning i ytterhjulet


M_roll_fram = 0.5 * Fc * (h_tp - h_rc) # Krängningsmoment på framaxeln kring RC, 0.5 för att vi vill bara ha en fjäder
delta_Fa = M_roll_fram / (b * np.cos(theta)) # Kraftökning i ytterfjädern, 
#b är med pga kraftökningarna och minskningarna på respektive sida morverkar krängningmomentet med f*b/2, alltså F*b = M_roll_fram. 
Ffa = Ffs + delta_Fa
Ffb = Ffs - delta_Fa


z_min = phi_min*b/2
z_mål = phi_mål*b/2
z_max = phi_max*b/2
delta_min = np.cos(theta)*z_min
delta_mål = np.cos(theta)*z_mål
delta_max = np.cos(theta)*z_max

c_min = delta_Fa/delta_min
c_mål = delta_Fa/delta_mål
c_max = delta_Fa/delta_max
F_max = 0.4*m*g
F0 = 0.15*m*g
print(Ffb)
forcelist_mål = np.array([0, F0, Ffb, Ffs, Ffa, F_max])
delt = np.array(forcelist_mål/c_mål)
plt.plot(delt, forcelist_mål)
#plt.plot([delt[1], delt[1]], [0, forcelist_mål[1]], color='gray', linestyle= '--', label= 'F_noll')
#plt.plot([0, delt[1]], [forcelist_mål[1], forcelist_mål[1]], color='gray', linestyle= '--', label= 'delta0')
plt.plot(delt[1], forcelist_mål[1], 'o', color='red', label='Förspänd kraft')
plt.plot(delt[2], forcelist_mål[2], 'o', color='blue', label='Avlastad kraft')
plt.plot(delt[3], forcelist_mål[3], 'o', color='green', label='Statisk kraft')
plt.plot(delt[4], forcelist_mål[4], 'o', color='pink', label='Kurvkraft')
plt.plot(delt[5], forcelist_mål[5], 'o', color='cyan', label='Maximal kraft')
plt.legend()
plt.show()


di = 0.1 #innerdiameter
d = 10e-3   #tråddiameter
dy = di + 2*d  #ytterdiameter
flw = 100e9  #Lättaste massa hitils. 
fl = []   #godkänd fjäder
while dy < 0.2:
    d = 10e-3
    dy = di+d*2
    D = di + d
    k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3
    n = 2   
    #loopa över alla diametrar för att kunna hitta lättaste fjäder. 
    while (((G*(d**4))/(8*(D**3)*n) <= c_min or (G*(d**4))/(8*(D**3)*n) >= c_max) or (k*8*F_max*D)/(np.pi*(d**3)) > tau_t) and d <= 17e-3 and dy <= 0.2: 
        k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3  #beräkna korrektionsfaktor
        n = 2   #start varv
        c = (G*(d**4))/(8*(D**3)*n)   #beräkna c för aktuell fjäder. 
        L0max = 0.4 + (F0 / c)     #beräkna längd för aktuell fjäder. 
        while n < (L0max - F_max/c)/(1.25*d) - 1:  #Villkor för frigång omskrivet för antalet varv. 
            L0 = 1.25*(n+1)*d + F_max/c
            if (G*(d**4))/(8*(D**3)*n) >= c_min and (G*(d**4))/(8*(D**3)*n) <= c_max and (k*8*F_max*D)/(np.pi*(d**3)) < tau_t and L0 <= L0max and L0 < 2.6*D:
                #beräkna massa osv
                p = (L0-2*d)/(n)
                l = (n + 1)*(np.sqrt((np.pi*D)**2 + p**2))
                V = (np.pi*d**2)*l/4
                massa = V*rho
                if massa < flw:
                    flw = massa
                    fl = [massa, d, D, di, dy, n, L0, c, k]
            n += 1
            c = (G*(d**4))/(8*(D**3)*n)
            L0max = 0.4 + (F0/c)
        d = round(d + 0.5e-3, 6)
        dy = di + 2*d
        D = di + d
        k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3
        n = 2
    di = round(di + 0.001, 6)
   
    dy = di + 1*10e-3

print('vikt: ', flw, 'parametrar', fl)

massa, d, D, di, dy, n, L0, c, k = fl

if L0 > 2.6*D:
    print('knäcker')
elif di < 0.1:
    print('för liten')
elif dy > 0.2:
    print('för stor')
elif (k*8*F_max*D)/(np.pi*(d**3)) > tau_t:
    print('plasticerar')
elif n > (L0 - F_max/c)/(1.25*d) - 1:
    print('bottnar')
elif L0-F0/c > 0.4:
    print('För lång')
else:
    print('PENIS')



'''print('di:', di, 'd', d, 'dy:', dy, 'n:', n)
print((G*(d**4))/(8*(D**3)*n), c_min)
if (G*(d**4))/(8*(D**3)*n) >= c_min:
    print('1')
if (G*(d**4))/(8*(D**3)*n) <= c_max:
    print('2')
if (k*8*F_max*D)/(np.pi*(d**3)) < tau_t:
    print('3')'''
