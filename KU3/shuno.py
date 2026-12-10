import numpy as np
import matplotlib.pyplot as plt
theta = np.deg2rad(15) #Fjäderns vinkel [rad]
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
phi_min = np.deg2rad(2.25) #Minst tillåten vinkel [rad]
phi_max = np.deg2rad(2.75) #Största tillåten vinkel [rad]
g = 9.82 

Fh = m*g/4 #Statisk hjulkraft [N]
Ffs = Fh/np.cos(theta) #Statisk fjäderkraft [N]
Fc = (m*v**2)/R #Centrifugalkraft [N]
print('stat. hjul', Fh)
print('stat, fjäder', Ffs)


a = np.array([[1, 1],  
            [-b/2, b/2]]) #Matris till ekvationssystem för friläggning
B = np.array([m*g, -1*Fc*h_rc - Fc*(h_tp-h_rc)]) #Vektor för ekv.sys
sol = np.linalg.solve(a, B)
Fha = sol[0]/2 #Hjulkraft för ytterhjul [N]
Fhb = sol[1]/2 #Hjulkraft för innerhjul [N]

print('dyn. hjul', Fha, Fhb)

#Ffa = Fha / np.cos(theta)
#Ffb = Fhb / np.cos(theta)

#delta_Fa = Ffa - Ffs #Kraftökning i ytterhjulet


M_roll_fram = 0.5 * Fc * (h_tp - h_rc) # Krängningsmoment på framaxeln kring RC, 0.5 för att vi vill bara ha en fjäder
delta_Fa = M_roll_fram / (b * np.cos(theta)) # Kraftökning i ytterfjädern, 
#b är med pga kraftökningarna och minskningarna på respektive sida morverkar krängningmomentet med f*b/2, alltså F*b = M_roll_fram. 
Ffa = Ffs + delta_Fa
Ffb = Ffs - delta_Fa

print('dyn. fjäd', Ffa, Ffb)


z_min = phi_min*b/2 #Den vertikala förskjutningen där fjädern fäster i karossen
z_mål = phi_mål*b/2
z_max = phi_max*b/2
delta_min = np.cos(theta)*z_min #Fjäderns faktiska förskjutning
delta_mål = np.cos(theta)*z_mål
delta_max = np.cos(theta)*z_max

c_min = delta_Fa/delta_max #Kravvärden på fjäderkonstant efter tillåten förskjutning av fjäder
c_mål = delta_Fa/delta_mål
c_max = delta_Fa/delta_min
F_max = 0.4*m*g #Största kraften [N] används för dimensionering mot plasticering
F0 = 0.15*m*g #Given förspänningskraft [N]
forcelist_mål = np.array([0, F0, Ffb, Ffs, Ffa, F_max]) #Dom olika krafterna fjädern kan uppleva
delt = np.array(forcelist_mål/c_mål) #Förskjutning vid dessa krafter med målfjäderkonstant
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
i = 0
while dy < 0.2: #Loopar över fjäderns tillåtna innerdiametrar
    d = 10e-3 #Börjar med minsta tillåten tråddiameter [m]
    dy = di+d*2 #Ytterdiameter [m]
    D = di + d #Medeldiameter [m]
    k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3 #Korrektionsfaktor för dim. mot plastiering
    n = 2   
    #loopa över alla tråddiametrar för att kunna hitta lättaste fjäder. 
    while d <= 17e-3 and dy <= 0.2: 
        k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3  #beräkna korrektionsfaktor
        n = 2   #start varv
        c = (G*(d**4))/(8*(D**3)*n)   #beräkna c för aktuell fjäder. 
        L0max = 0.4 + (F0 / c)     #Längsta tillåten längd enligt utrymmeskrav 
        while n < (L0max - F_max/c)/(1.25*d) - 1:  #Villkor för frigång omskrivet för antalet varv. 
            L0 = 1.25*(n+1)*d + F_max/c #Kortast möjliga fjäder för att undvika bottning 
            if (G*(d**4))/(8*(D**3)*n) >= c_min and (G*(d**4))/(8*(D**3)*n) <= c_max and (k*8*F_max*D)/(np.pi*(d**3)) < tau_t and L0 <= L0max and L0 < 2.6*D:#Kontroll om fjäder uppfyller samtliga krav
                p = (L0-2*d)/(n) #Fjäderns stigning [m]
                l = (n + 1)*(np.sqrt((np.pi*D)**2 + p**2)) #Trådlängd [m]
                V = (np.pi*d**2)*l/4 #Fjädervolym [m^3]
                massa = V*rho #Fjädermassa [kg]
                if massa < flw: #Jämför fjädermassa med nuvarande lättaste fjäder
                    i += 1
                    flw = massa #Skriver över lättaste massan
                    fl = [massa, d, D, di, dy, n, L0, c, k] #Skriver över parametrar för lättaste fjädern
            n += 1 #Ökar antal varv
            c = (G*(d**4))/(8*(D**3)*n) #Ny fjäderkonstant
            L0max = 0.4 + (F0/c) #Ny längsta fjäderlängd
        d = round(d + 0.5e-3, 6) #Ökar fjäderdiameter
        dy = di + 2*d 
        D = di + d
        k = 1 + (5*d/(4*D)) + ((7/8)*(d/D)**2) + (d/D)**3
        n = 2
    di = round(di + 0.001, 6) #Ökar innerdiameter
   
    dy = di + 1*10e-3

print('vikt: ', flw, 'parametrar', fl)

massa, d, D, di, dy, n, L0, c, k = fl

#Sista kontroll om beräknad lättaste fjäder uppfyller samtliga krav.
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
    print('djgheuhetu9hbtu9p') #Fjädern klarar samtliga krav

print(fl)

print(i)

print(c_max)
print(c_min)