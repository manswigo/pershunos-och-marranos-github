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
#print(max(sig_b))
sig_n = N/As
#print((sig_n))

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

def rita_kraft_delta_diagram(F0, cs, ck, Fn=0):
    # Beräkna skärningspunkt (obelastad) och startpunkt för ck
    x_mote = F0 / cs
    x_k = x_mote + (F0 / ck)

    # Beräkna läge och krafter vid yttre dragkraft Fn
    delta_x = Fn / (cs + ck)
    x_ny = x_mote + delta_x
    Fs = F0 + cs * delta_x
    Fk = max(0, F0 - ck * delta_x)

    y_max = max(F0, Fs) * 1.25
    x_max = max(x_k, x_ny) * 1.25

    plt.figure(figsize=(7, 5))

    # Rita styvhetslinjerna (c_s och c_k)
    plt.plot([0, x_max * 0.9], [0, cs * x_max * 0.9], color="red", linewidth=2, label="$c_s$")
    x_topp_ck = x_k - (y_max * 0.9) / ck
    plt.plot([x_k, x_topp_ck], [0, y_max * 0.9], color="navy", linewidth=2, label="$c_k$")

    # Rita de tre axlarna (F_s, F_k och delta-axeln)
    plt.plot([0, 0], [0, y_max], color="red", linewidth=1.5)
    plt.plot([x_k, x_k], [0, y_max], color="navy", linewidth=1.5)
    plt.plot([0, x_max], [0, 0], color="black", linewidth=1.5)

    # Hjälplinjer för F0
    plt.plot([x_mote, x_mote], [0, F0], color="gray", linestyle="--", linewidth=1)
    plt.plot([0, x_max], [F0, F0], color="black", linewidth=1)
    plt.plot(x_mote, F0, "o", color="lightblue", markeredgecolor="black", zorder=5)

    # Om yttre last Fn läggs på: rita kraftpil och projektioner för Fs och Fk
    if Fn > 0:
        # Vertikal kraftpil för Fn mellan Fk och Fs
        plt.annotate(
            "", xy=(x_ny, Fs), xytext=(x_ny, Fk),
            arrowprops=dict(arrowstyle="->", color="crimson", lw=2.5), zorder=6
        )
        plt.text(x_ny + 0.02 * x_k, (Fs + Fk) / 2, "$F_N$", color="crimson",
                 va="center", fontsize=12, fontweight="bold")

        # Hjälplinjer ut till axlarna för Fs och Fk
        plt.plot([0, x_ny], [Fs, Fs], color="red", linestyle=":", linewidth=1)
        plt.plot([x_ny, x_k], [Fk, Fk], color="navy", linestyle=":", linewidth=1)
        plt.plot([x_ny, x_ny], [0, Fk], color="gray", linestyle="--", linewidth=1)

        # Etiketter för Fs och Fk på respektive y-axel
        plt.text(-0.02 * x_k, Fs, "$F_s$", color="red", ha="right", va="center", fontsize=11)
        plt.text(x_k + 0.02 * x_k, Fk, "$F_k$", color="navy", ha="left", va="center", fontsize=11)

        # Måttlinje för extra töjning delta_delta
        y_dd = -0.10 * y_max
        plt.plot([x_mote, x_ny], [y_dd, y_dd], color="black", linewidth=1)
        plt.text((x_mote + x_ny) / 2, y_dd - 0.02 * y_max, "$\\Delta\\delta$",
                 ha="center", va="top", fontsize=10)

    # Måttlinje längst ner för total förspänningsdeformation
    y_matt = -0.25 * y_max
    plt.plot([0, 0], [y_matt - 0.03 * y_max, 0], color="black", linewidth=1)
    plt.plot([x_k, x_k], [y_matt - 0.03 * y_max, 0], color="black", linewidth=1)
    plt.plot([0, x_k], [y_matt, y_matt], color="black", linewidth=1)
    plt.plot(0, y_matt, "<", color="black")
    plt.plot(x_k, y_matt, ">", color="black")
    plt.text(x_k / 2, y_matt + 0.02 * y_max, "$\\delta_{0s} + |\\delta_{0k}|$",
             ha="center", va="bottom", fontsize=11)

    # Axeltitlar
    plt.text(-0.02 * x_k, F0, "$F_0$", ha="right", va="center", fontsize=12)
    plt.text(0, y_max * 1.03, "$F_s$", ha="center", fontsize=12)
    plt.text(x_k, y_max * 1.03, "$F_k$", ha="center", fontsize=12)
    plt.text(x_max * 1.02, 0, "$\\delta$", va="center", fontsize=12)

    plt.legend(loc="upper left")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


#indata för skruvar, ändrar beroende för skruv, start M30 klass 8.8
#det som står här i slutet är den skruven som klarade  kravet. 
#M30
"""
dw = 0.04275 #beror på skruv, anliggningsdiameter
dh = 0.033 #beror på skruvkuv, håldiameter frigående. 
E_standard = 210e9
Es = 210e9 #E_modul skruv
Ek = 210e9 #E-modul hylsa
F0 = 100 #N
d = 0.03 #skuvens nominella diameter (M30 tex), ta från diagram. 
d1 = 0.026211 #skruvens inre diameter, ta från diagram
Lk = 2*tf #klämlängd, se bild i intruktion
l2 = 0.035  #gängade längden inom klämlängden, ändra beroende på skruv
l1 = Lk - l2          # Ogängades skaftlängden
P_skruv = 0.0035   #Delning
d_medel = 0.027727   #medeldiameter
"""
#M36
"""
dw = 0.05111 #beror på skruv, anliggningsdiameter
dh = 0.039 #beror på skruvkuv, håldiameter frigående. 
E_standard = 210e9
Es = 210e9 #E_modul skruv
Ek = 210e9 #E-modul hylsa
d = 0.036 #skuvens nominella diameter (M30 tex), ta från diagram. 
d1 = 0.031670 #skruvens inre diameter, ta från diagram
Lk = 2*tf #klämlängd, se bild i intruktion
l2 = d*2 + 0.025  #gängade längden inom klämlängden, ändra beroende på skruv, Formel enligt iso standrard för skruva >200mm
l1 = Lk - l2          # Ogängades skaftlängden
P_skruv = 0.004   #Delning
d_medel = 0.033402   #medeldiameter
"""
#M42, håller men är nära. 
"""
dw = 0.05995 #beror på skruv, anliggningsdiameter
dh = 0.045 #beror på skruvkuv, håldiameter frigående. 
E_standard = 210e9
Es = 210e9 #E_modul skruv
Ek = 210e9 #E-modul hylsa
d = 0.042 #skuvens nominella diameter (M30 tex), ta från diagram. 
d1 = 0.037129 #skruvens inre diameter, ta från diagram
Lk = 2*tf #klämlängd, se bild i intruktion
l2 = d*2 + 0.025  #gängade längden inom klämlängden, ändra beroende på skruv, Formel enligt iso standrard för skruva >200mm
l1 = Lk - l2          # Ogängades skaftlängden
P_skruv = 0.0045   #Delning
d_medel = 0.039077   #medeldiameter
"""
#M45
dw = 0.06470 #beror på skruv, anliggningsdiameter
dh = 0.048 #beror på skruvkuv, håldiameter frigående. 
E_standard = 210e9
Es = 210e9 #E_modul skruv
Ek = 210e9 #E-modul hylsa
d = 0.045 #skuvens nominella diameter (M30 tex), ta från diagram. 
d1 = 0.040129 #skruvens inre diameter, ta från diagram
Lk = 2*tf #klämlängd, se bild i intruktion
l2 = d*2 + 0.025  #gängade längden inom klämlängden, ändra beroende på skruv, Formel enligt iso standrard för skruva >200mm
l1 = Lk - l2          # Ogängades skaftlängden
P_skruv = 0.0045   #Delning
d_medel = 0.042077   #medeldiameter

x1 = (Lk*dw/(Lk+dw)**2)**(1/3) #enligt boken för genomgående skruv
x2 = (Lk*dw/bf**2)**(1/3)


if bf <= dw:  #if sats för rätt fall av beräkning för tvärsnittsarean, enligt boken. 
    A_ekv = (np.pi/4)*(bf**2 - dh**2)
elif bf < (Lk + dw):
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*(bf - dw)*dw*((x2 + 1)**2 - 1)
else:  # bf >= Lk + dw
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*Lk*dw*((x1 + 1)**2 - 1)


A_skruv = (np.pi*d**2)/4  #Nominell tvärsnittarea
A_skruv_inre = (np.pi*d1**2)/4   #inre tvärsnittsarea (gänga)

#delta_huvud = 0.4*d1/(E_standard*A_skruv)   #Deformation enligt VDI
#delta_mutter = 0.5*d1/(E_standard*A_skruv_inre) + 0.4*d1/(E_standard*A_skruv)   #deformation enligt vdi
#+ delta_huvud + delta_mutter 

cs_inverse = l1/(E_standard*A_skruv) + l2/(E_standard*A_skruv_inre)  #Deformationen av skruven (delta_S), serikopplas, gängad och icke gängad del. 
#Första är för ogängade delen och dens area, andra är för gängade delen och dens area. 

cs = 1/cs_inverse  #skruv styvhet
ck = (Ek * A_ekv) / Lk     #Hylsa styvhet. 

#För att undvika gladd vill vi ha Fk>0  

#Lastfaktor
phi = ck/(cs+ck)
phi2 = cs/(cs+ck) #faktiskt lastfaktor

F_0_min = phi * Fn_drag_max #Beräkning av förspänning utan sättning enligt boken
print("minsta förspänning", F_0_min * 1e-3, "kN")

#Kontaktytor: 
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


# Total sättning i meter
#använder sättningen för endast axialbelastning, pga beräknar för förspänningen
delta_pl = (4e-6 + (2e-6)*5)  # [m]

# Sättningskompenserad förspänningskraft 
F_0_ny = F_0_min + delta_pl * (ck * cs) / (ck + cs)
print("Nödvändig förspänning inklusive sättning (F_0_ny):", F_0_ny * 1e-3, "kN")

rita_kraft_delta_diagram(F_0_ny, cs, ck, Fn = Fn_drag_max) #F-delta diagram för förspänningen som behövs. 

# P tas från tabell, friktion ifrån instruktioner, d medel tabell, rm = medelanliggningradie
#testas med M30 skruv först. 

my_min = 0.12
my_max = 0.20
#dessa är konstanta
my_b_min = 0.10
my_b_max = 0.20   


r_m = (dw + dh) / 4 #från presentation, anliggningdiameter + frigående hål diameter (medel)

def Atdragningmoment(F, P, my, d_medel, my_b, r_m):
    M = F*(0.16*P + 0.58*my*d_medel + my_b*r_m)
    return M

moment_min = Atdragningmoment(F_0_ny, P_skruv, my_min, d_medel, my_b_min, r_m)
moment_max = Atdragningmoment(F_0_ny, P_skruv, my_max, d_medel, my_b_max, r_m)

print("åtdragningsmoment med minst friktion", moment_min)
print("åtragningmoment med högst friktion", moment_max)


def high_friktion(P, my_f, d_medel, my_b_f, r_m):

    F_0_max = moment_max/(0.16*P + 0.58*my_f*d_medel + my_b_f*r_m)
    return F_0_max

F_0_secret = high_friktion(P_skruv, my_min, d_medel, my_b_min, r_m)  #vad händer om man använder samma högsta moment, med lägre friktion

print("f secret", F_0_secret * 1e-3, "kN")


Fs_max = F_0_secret + (phi2)*Fn_drag_max  #Maximala skruvkraften fås ifrån värsta friktionsfallet

A_skruvtvär = np.pi*((d_medel + d1)**2)/16

sigma_s = Fs_max/A_skruvtvär  #skruvens spänning
hallfklass_kvot = 0.8   #hållfklass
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

sigma_a = delta_fs /(2*A_skruvtvär )  #amplitudspänningen  enligt boken

print("Spänningsamplitud sigma_a:", sigma_a * 1e-6, "MPa")

sigma_a_till = 30e6  #tillåten spänningsamplitud enligt uppgift

if sigma_a > sigma_a_till: #pga utmattning
    print("nej den håller ej", sigma_a * 1e-6, "MPa", sigma_a_till * 1e-6, "MPa")
else:
    print("ja den håller", sigma_a * 1e-6, "MPa", sigma_a_till * 1e-6, "MPa")






