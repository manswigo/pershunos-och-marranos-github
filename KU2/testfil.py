import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

data = pd.read_csv('indata.csv', sep=';', decimal=',')
rho = 1.225  # [kg/m^3]
tid = data['Tid'].values
vind = data['Wind'].values

Cp = 0.45
Cpteoretisk = 16/27
Ct = 0.8  # Thrust-koefficient
k = 1
h = 56.5  # Höjd torn [m]
Rtorn = 7.5/2  # [m]
dd = 2*Rtorn  # Delningsdiameter [m]
nb = 100.00  # Antal skruvar [st]
Td = 199.38  # Turbindiameter [m]
Pmax = 10e6  # Max generatoreffekt [W]
tf = 175e-3  # Flänstjocklek [m]
bf = 300e-3  # Flänsbredd [m]
Mt = 230.2e3  # Tornmassa [kg]
Mn = 250e3  # Nacellmassa [kg]
Mtb = 48e3  # Bladmassa [kg]
tfl = 55.01e-3  # Väggtjocklek vid fläns [m]
g = 9.81  # [m/s^2]

Di = 2*Rtorn + bf  # Innerdiameter [m]
Do = Di + 2*tfl  # Ytterdiameter [m]
As = np.pi*(Do**2 - Di**2)/4  # Tvärsnittsarea [m^2]
Ws = np.pi*(Do**4 - Di**4)/(32*Do)  # Böjmotstånd [m^3]
Mtot = Mt + Mn + 3*Mtb  # Kraftverkets totala massa [kg]
N = Mtot*g  # Normalkraft från egenvikt [N]

# Rotorarea och effektberäkning enligt instruktionen
A = (np.pi*Td**2)/4
P_teoretisk = 0.5*rho*A*Cpteoretisk*(vind**3)
P_turbin = P_teoretisk * (Cp / Cpteoretisk)  # Motsvarar 0.5 * rho * A * Cp * vind**3

vmark = (Pmax / (0.5*rho*A*Cp))**(1/3)  # Märkvindhastighet [m/s]
Ftryck_mark = 0.5*rho*Ct*A*vmark**2  # Tryckkraft vid märkvind [N]

# Jämför beräknad turbineffekt med generatorns märkeffekt Pmax
Ftryck = np.array([])
for v, P in zip(vind, P_turbin):
    if P <= Pmax:
        Ftryck = np.append(Ftryck, 0.5*rho*Ct*A*v**2)
    else:
        Ftryck = np.append(Ftryck, Ftryck_mark*(vmark/v)**k)

M = h*Ftryck

sig_b = M/Ws
print("Max böjspänning:", max(sig_b))
sig_n = N/As
print("Normalspänning egenvikt:", sig_n)

sig_tot_bak = sig_b + sig_n
sig_tot_fram = sig_b - sig_n
Aseg = As/nb
Fn_tryck = sig_tot_bak * Aseg
Fn_drag = sig_tot_fram * Aseg
Fn_tryck_max = max(Fn_tryck)
Fn_drag_max = max(Fn_drag)
print(Fn_tryck_max*1e-3, 'kN', Fn_drag_max*1e-3, 'kN')