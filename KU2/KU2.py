import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
data = pd.read_csv('indata.csv', sep=';', decimal = ',')
rho = 1.225 #[kg/m^3]
tid = data['Tid'].values
vind = data['Wind'].values
Pturbin = np.array([])
Cp = 0.45
Cpteoretisk = 16/27
Ct = 0.8 #Trust koefficient
k = 1 
h = 56.5 #Höjd torn [m]
Rtorn = 7.5/2 #[m]
dd = 2*Rtorn #Delningsdiamater [m]
nb = 100.00 #Antal skruvar [st]
Td = 199.38 #Turbindiameter [m]
Pmax = 10e6 #Max effekt [W]
tf = 175e-3 #Flänstjocklek [m]
bf = 300e-3 #Flänsbredd [m]
Mt = 230.2e3 #Tornmassa [kg]
Mn = 250e3 #Nacellmassa [kg]
Mtb = 48e3 #Bladmassa [kg]
tfl = 55.01e-3 #Väggtjocklek vid fläns [m]
g = 9.82 #[m/s^2]
Di = 2*Rtorn + bf #Innerdiameter [m]
Do = Di + 2*tfl #Ytterdiameter [m]
As = np.pi*(Do**2 - Di**2)/4 #Tvärsnittsarea [m^2]
Ws = np.pi*(Do**4 - Di**4)/(32*Do) #Böjmotstånd [m^3]   
Mtot = (Mt + Mn + 3*Mtb) #Kraftverketstotala massa [m]
N = Mtot*g #Normalspänning [Pa]


A = (np.pi*Td**2)/4
Pturbin = 0.5*rho*A*Cpteoretisk*(vind**3)
Pmark = Pmax*(Cp/Cpteoretisk)
vmark = (Pmax/(0.5*rho*A*Cp))**(1/3) #Märkvind
Ftryck_mark = 0.5*rho*Ct*A*vmark**2 #Märktryck, beror på märkvind
Ftryck = np.array([])
for v in vind:  #Bestämmer tryck beroende på vind
    if v < vmark: # ändrade tecken 
        Ftryck = np.append(Ftryck, 0.5*rho*Ct*A*v**2)
    else:
        Ftryck = np.append(Ftryck, Ftryck_mark*(vmark/v)**k)
M = h*Ftryck

sig_b = M/Ws
print(max(sig_b))
sig_n = N/As
print((sig_n))

sig_tot_bak = sig_b + sig_n
sig_tot_fram = sig_b - sig_n
Aseg = As/nb
Fn_tryck = sig_tot_bak * Aseg
Fn_drag = sig_tot_fram * Aseg
Fn_tryck_max = max(Fn_tryck)
Fn_drag_max = max(Fn_drag)
print(Fn_tryck_max*1e-3, 'kN', Fn_drag_max*1e-3, 'kN')   #real

#Eftersom indatan består av diskreta mätpunkter under 10 minuter råkar ingen enskild datapunkt träffa v_märk på decimalen. 
# Den närmaste mätpunkten ligger strax under eller strax över v_märk.
# vilket ger en tryckkraft och därmed draglast per skruv som är cirka 1kN lägre än det teoretiska maxvärdet vid exakt V_märk

Fn_drag_teori = (Ftryck_mark*h/Ws - sig_n)*Aseg
print(Fn_drag_teori*1e-3, "kN")  #Teoretiska högsta
#koden tar största värdet som faktiskt finns i datan, istället för det teoretiska högsta
#det teoretiska högsta används enbart om en mätpunkt råkar träffa märkvinden exakt. 


"""
def f_delta(skruv, hylsa, d0):
    Eskruv = skruv[0]
    Askruv = skruv[1]
    Lskruv = skruv[2]
    Ehylsa = hylsa[0]
    Ahylsa = hylsa[1]
    Lhylsa = hylsa[2]
    
    cs = (Eskruv*Askruv)/Lskruv
    ck = (Ehylsa*Ahylsa)/Lhylsa
    F = np.array(list((range(5000))))
    deltas = F/cs
    deltak = -1*(F/ck) + d0
    plt.plot(deltas, F)
    plt.plot(deltak, F)
    plt.show()
    return(cs, ck)
f_delta([210*10**9, 1, 1], [210*10**9, 1, 0.8], 0.2)

"""

import matplotlib.pyplot as plt

def rita_kraft_delta_diagram(F0, cs, ck):
    

    # Beräkna skärningspunkt och startpunkt för ck
    x_mote = F0 / cs
    x_k = x_mote + (F0 / ck)

    plt.figure(figsize=(6, 4.5))

    # Rita styvhetslinjerna (c_s och c_k)
    plt.plot([0, x_mote * 1.2], [0, F0 * 1.2], color="red", linewidth=2, label="$c_s$")
    x_topp_ck = x_k - (F0 * 1.2) / ck
    plt.plot([x_k, x_topp_ck], [0, F0 * 1.2], color="navy", linewidth=2, label="$c_k$")

    # Rita de tre axlarna (F_s, F_k och delta-axeln)
    plt.plot([0, 0], [0, F0 * 1.3], color="red", linewidth=1.5)
    plt.plot([x_k, x_k], [0, F0 * 1.3], color="navy", linewidth=1.5)
    plt.plot([0, x_k * 1.2], [0, 0], color="black", linewidth=1.5)

    # Vertikal och horisontell linje genom skärningspunkten
    plt.plot([x_mote, x_mote], [0, F0], color="gray", linestyle="--", linewidth=1)
    plt.plot([0, x_k * 1.2], [F0, F0], color="black", linewidth=1)

    # Skärningspunkten
    plt.plot(x_mote, F0, "o", color="lightblue", markeredgecolor="black", zorder=5)

    # Måttlinje längst ner
    y_matt = -0.25 * F0  #Varr vi vill ha måttlinjen
    plt.plot([0, 0], [y_matt - 0.03 * F0, 0], color="black", linewidth=1)  #Plottar sidolinjerna
    plt.plot([x_k, x_k], [y_matt - 0.03 * F0, 0], color="black", linewidth=1)
    plt.plot([0, x_k], [y_matt, y_matt], color="black", linewidth=1)   #plottar horisontella linjen
    plt.plot(0, y_matt, "<", color="black")
    plt.plot(x_k, y_matt, ">", color="black")  #plottar pilarna
    plt.text(x_k / 2, y_matt + 0.03 * F0, "$\\delta_{0s} + |\\delta_{0k}|$", ha="center", va="bottom", fontsize=11)   #PLottar text

    # Etiketter
    plt.text(-0.03 * x_k, F0, "$F_0$", ha="right", va="center", fontsize=12)
    plt.text(0, F0 * 1.33, "$F_s$", ha="center", fontsize=12)
    plt.text(x_k, F0 * 1.33, "$F_k$", ha="center", fontsize=12)
    plt.text(x_k * 1.22, 0, "$\\delta$", va="center", fontsize=12)

    plt.legend()
    plt.axis("off")
    plt.show()


dw = 0.04275 #beror på skruv
dh = 0.033 #beror på dkuv, skruvdiameter inre
E_standard = 210e9
Es = 210e9 #E_modul skruv
Ek = 210e9 #E-modul hylsa
F0 = 100 #N
d1 = 0.03 #skuvens nominella diameter, ta från diagram. 
d2 = 0.026211 #skruvens inre diameter, ta från diagram
Lk = 2*tf #klämlängd, se bild i intruktion
l2 = 0.035  #gängade längden inom klämlängden, ändra beroende på skruv
l1 = Lk - l2          # Ogängades skaftlängden


x1 = (Lk*dw/(Lk+dw)**2)**(1/3) #enligt boken för genomgående skruv
x2 = (Lk*dw/bf**2)**(1/3)


if bf <= dw:  #if sats för rätt fall av beräkning för tvärsnittsarean, enligt boken. 
    A_ekv = (np.pi/4)*(bf**2 - dh**2)
elif bf < (Lk + dw):
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*(bf - dw)*dw*((x2 + 1)**2 - 1)
else:  # bf >= Lk + dw
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*Lk*dw*((x1 + 1)**2 - 1)


A_skruv = (np.pi*d1**2)/4  #Nominell tvärsnittarea
A_skruv_inre = (np.pi*d2**2)/4   #inre tvärsnittsarea
delta_huvud = 0.4*d1/(E_standard*A_skruv)   #Deformation enligt VDI
delta_mutter = 0.5*d1/(E_standard*A_skruv_inre) + 0.4*d1/(E_standard*A_skruv)   #deformation enligt vdi


cs_inverse = l1/(E_standard*A_skruv) + l2/(E_standard*A_skruv_inre) + delta_huvud + delta_mutter  #Deformationen av skruven (delta_S)

cs = 1/cs_inverse  #skruv styvhet
ck = (Ek * A_ekv) / Lk     #Hylsa styvhet. 
#rita_kraft_delta_diagram(F0, cs, ck)

#För att undvika gladd vill vi ha Fk>0  

#Lastfaktor
phi = ck/(cs+ck)
phi2 = cs/(cs+ck) #real

F_0_min = phi * Fn_drag_max #Beräkning av förspänning utan sättning
print("minsta förspänning", F_0_min * 1e-3, "kN")

#Kontaktytor!
#skruvskalle - bricka
#Bricka - övre fläns
#övre fläns - undre fläns
#undre fläns - bricka
#bricka - mutter
#gängkontakt

#H = 4 Ra
#kategori 5, (tryckbrickor, anliggningsytor)
#0.4-1.6 Ra, väljer att använda Ra = 1.6 mikrometer (mer säkerhet)
#detta ger H = 6.5 mikrometer


# Total plastisk sättning i meter
#använder sättningen för axialbelastning, pga beräknar för förspänningen
delta_pl = (4e-6 + (2e-6)*5)  # [m]

# Sättningskompenserad förspänningskraft 
F_0_ny = F_0_min + delta_pl * (ck * cs) / (ck + cs)
print("Nödvändig förspänning inklusive sättning (F_0_ny):", F_0_ny * 1e-3, "kN")
rita_kraft_delta_diagram(F_0_ny, cs, ck)

# P tas från tabell, friktion ifrån instruktioner, d medel tabell, rm = d_medel/2
#testas med M30 skruv först. 

my_min = 0.12
my_max = 0.20

my_b_min = 0.10
my_b_max = 0.20
P_skruv = 0.0035
d_medel = 0.027727
r_m = d_medel / 2

def Atdragningmoment(F, P, my, d_medel, my_b, r_m):
    M = F*(0.16*P + 0.58*my*d_medel + my_b*r_m)
    return M

moment_min = Atdragningmoment(F_0_ny, P_skruv, my_min, d_medel, my_b_min, r_m)
moment_max = Atdragningmoment(F_0_ny, P_skruv, my_max, d_medel, my_b_max, r_m)

print("åtdragningsmoment med minst friktion", moment_min)
print("åtragningmoment med högst friktion", moment_max)


def low_friktion(P, my_f, d_medel, my_b_f, r_m):

    F_0_max = moment_max/(0.16*P + 0.58*my_f*d_medel + my_b_f*r_m)
    return F_0_max

F_0_secret = low_friktion(P_skruv, my_min/2, d_medel, my_b_min/2, r_m)

print("f secret", F_0_secret * 1e-3, "kN")


Fs = F_0_ny + (phi2)*Fn_drag_max

A_skruvtvär = np.pi*((d_medel + d2)**2)/16

sigma_s = Fs/A_skruvtvär
hallfklass_kvot = 0.8
sigma_b = 800e6
sigma_flyt = hallfklass_kvot*sigma_b


if sigma_s > sigma_flyt: #pga flytning
    print("nej den håller ej", sigma_s * 1e-6, "MPa", sigma_flyt * 1e-6, "MPa")
else:
    print("ja den håller", sigma_s * 1e-6, "MPa", sigma_flyt * 1e-6, "MPa")


#utgå ifrån ekvation 2.21 i boken
#vi får då 
#deltaFs = phi2 * delta Fn

delta_Fn = max(Fn_drag) - min(Fn_drag)   #som formel ovan

delta_fs = delta_Fn * phi2   #skillnaden mellan högsta och lägsta skurvkraften

sigma_a = delta_fs /(2*A_skruvtvär )  #amplitudspänningen

print("Spänningsamplitud sigma_a:", sigma_a * 1e-6, "MPa")

sigma_a_till = 30e6  #tillåten spänningsamplitud enligt uppgift

if sigma_a > sigma_a_till: #pga flytning
    print("nej den håller ej", sigma_a * 1e-6, "MPa", sigma_a_till * 1e-6, "MPa")
else:
    print("ja den håller", sigma_a * 1e-6, "MPa", sigma_a_till * 1e-6, "MPa")






