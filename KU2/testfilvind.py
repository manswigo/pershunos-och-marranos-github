import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def wind_to_thrust(wind, turbine_diameter, max_generator_power):
    """
    Converts wind speed to thrust force on the wind turbine rotor.

    Parameters
    ----------
    wind : array
        Wind speed [m/s]

    turbine_diameter : float
        Rotor diameter [m]

    max_generator_power : float
        Maximum generator power [W]
        3.4, 10, 15 MW

    Returns
    -------
    thrust : array
        Thrust force [N]
    """

    # Constants
    rho = 1.225              # Air density [kg/m^3]
    Cp_turbine_max = 0.45    # Maximum turbine power coefficient [-]
    Ct_max = 0.8             # Maximum thrust coefficient [-]
    k = 1                    # Thrust decline exponent above rated wind speed

    wind = np.asarray(wind, dtype=float)

    # Swept rotor area
    swept_area = np.pi * turbine_diameter**2 / 4

    # Rated wind speed
    rated_wind_speed = (max_generator_power / (0.5 * rho * swept_area * Cp_turbine_max))**(1 / 3)

    # Thrust force at rated wind speed
    rated_thrust = (0.5 * rho * swept_area * Ct_max * rated_wind_speed**2)

    # Create thrust array
    thrust = np.zeros_like(wind)

    # Calculate thrust force for each wind speed
    for i, v in enumerate(wind):

        if v <= rated_wind_speed:

            thrust[i] = (0.5 * rho * swept_area * Ct_max * v**2)

        else:

            thrust[i] = (rated_thrust * (rated_wind_speed / v)**k)

    return thrust


# ---------------- Indata ----------------
data = pd.read_csv('indata.csv', sep=';', decimal=',')
tid = data['Tid'].values
vind = data['Wind'].values

h = 56.5          # Höjd torn [m]
Rtorn = 3.75      # [m]
dd = 2*Rtorn      # Delningsdiameter [m]
nb = 100          # Antal skruvar [st]
Td = 199.38       # Turbindiameter [m]
Pmax = 10e6       # Max generatoreffekt [W]
tf = 175e-3       # Flänstjocklek [m]
bf = 300e-3       # Flänsbredd [m]
Mt = 230.2e3      # Tornmassa [kg]
Mn = 250e3        # Nacellmassa [kg]
Mtb = 48e3        # Bladmassa [kg]
tfl = 55.01e-3    # Väggtjocklek vid fläns [m]
g = 9.81        # [m/s^2]

# ---------------- Torn ----------------
Di = 2*Rtorn + bf                       # Innerdiameter [m]
Do = Di + 2*tfl                         # Ytterdiameter [m]
As = np.pi*(Do**2 - Di**2)/4            # Tvärsnittsarea [m^2]
Ws = np.pi*(Do**4 - Di**4)/(32*Do)      # Böjmotstånd [m^3]
Mtot = (Mt + Mn + 3*Mtb)                # Total massa [kg]
N = Mtot*g                              # Tyngdkraft [N]

# ---------------- Tryckkraft från vind (kursens funktion) ----------------
Ftryck = wind_to_thrust(vind, Td, Pmax)     # [N] för varje tidpunkt
M = h*Ftryck                                # Böjmoment vid flänsen [Nm]

sig_b = M/Ws
sig_n = N/As
print("Max böjspänning [Pa]:", max(sig_b))
print("Normalspänning från egenvikt [Pa]:", sig_n)
print("Max tryckkraft [kN]:", max(Ftryck)*1e-3, "vid v =", vind[np.argmax(Ftryck)], "m/s")

sig_tot_bak = sig_b + sig_n       # lastfall 2, tryck (läsidan)
sig_tot_fram = sig_b - sig_n      # lastfall 1, drag (vindsidan)
Aseg = As/nb
Fn_tryck = sig_tot_bak * Aseg
Fn_drag = sig_tot_fram * Aseg
Fn_tryck_max = max(Fn_tryck)
Fn_drag_max = max(Fn_drag)


# --- NY BERÄKNING AV KRAFT PER SKRUV PÅ FLÄNSEN ---

# 1. Beräkna det totala böjmomentet från vinden (M är redan beräknad ovan)
# 2. Beräkna normalkraften från egenvikten (N är redan beräknad ovan)

# Radie till skruvcirkeln (används för att räkna om moment till kraft)
R_skruv = Rtorn # Eftersom dd = 2*Rtorn, är Rtorn radien till skruvarna

# Beräkna axiell kraft per skruv från momentet och egenvikten
# Momentet ger drag på ena sidan och tryck på andra. 
# Vi beräknar den mest utsatta skruven (läsidan, där drag och egenvikt adderas)
F_axiell_drag_max = (M / (R_skruv * nb)) - (N / nb)
F_axiell_tryck_max = (M / (R_skruv * nb)) + (N / nb)

# Eftersom M är en array (varierar med tiden/vinden), måste vi ta maxvärdet
Fn_drag_max = np.max(F_axiell_drag_max)
Fn_tryck_max = np.max(F_axiell_tryck_max)

# Skriv ut resultaten (i kN)
print("Max dragkraft per skruv:", Fn_drag_max * 1e-3, "kN")
print("Max tryckkraft per skruv:", Fn_tryck_max * 1e-3, "kN")

# VIKTIGT: Eftersom vi nu har ändrat Fn_drag_max, 
# kommer F_0_min (förspänningen) längre ner i koden att räknas om automatiskt. 
# phi * Fn_drag_max kommer nu att ge ett mycket mer realistiskt värde.

print(Fn_tryck_max*1e-3, 'kN', Fn_drag_max*1e-3, 'kN')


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
    y_matt = -0.25 * F0  # Var vi vill ha måttlinjen
    plt.plot([0, 0], [y_matt - 0.03 * F0, 0], color="black", linewidth=1)
    plt.plot([x_k, x_k], [y_matt - 0.03 * F0, 0], color="black", linewidth=1)
    plt.plot([0, x_k], [y_matt, y_matt], color="black", linewidth=1)
    plt.plot(0, y_matt, "<", color="black")
    plt.plot(x_k, y_matt, ">", color="black")
    plt.text(x_k / 2, y_matt + 0.03 * F0, "$\\delta_{0s} + |\\delta_{0k}|$", ha="center", va="bottom", fontsize=11)

    # Etiketter
    plt.text(-0.03 * x_k, F0, "$F_0$", ha="right", va="center", fontsize=12)
    plt.text(0, F0 * 1.33, "$F_s$", ha="center", fontsize=12)
    plt.text(x_k, F0 * 1.33, "$F_k$", ha="center", fontsize=12)
    plt.text(x_k * 1.22, 0, "$\\delta$", va="center", fontsize=12)

    plt.legend()
    plt.axis("off")
    plt.show()


# ---------------- Skruv och underlag (M30 först) ----------------
dw = 0.04275       # beror på skruv
dh = 0.033         # hålets diameter
E_standard = 210e9
Es = 210e9         # E-modul skruv
Ek = 210e9         # E-modul hylsa
d1 = 0.03          # skruvens nominella diameter
d2 = 0.026211      # skruvens inre diameter
Lk = 2*tf          # klämlängd, se bild i instruktion
l2 = 0.050         # gängade längden inom klämlängden, ändra beroende på skruv
l1 = Lk - l2       # ogängade skaftlängden

x1 = (Lk*dw/(Lk+dw)**2)**(1/3)   # fall a, genomgående hål
x2 = (Lk*dw/bf**2)**(1/3)        # fall b, genomgående hål

if bf <= dw:       # fall c
    A_ekv = (np.pi/4)*(bf**2 - dh**2)
elif bf < (Lk + dw):   # fall b
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*(bf - dw)*dw*((x2 + 1)**2 - 1)
else:              # fall a
    A_ekv = (np.pi/4)*(dw**2 - dh**2) + (np.pi/8)*Lk*dw*((x1 + 1)**2 - 1)

A_skruv = (np.pi*d1**2)/4          # Nominell tvärsnittsarea
A_skruv_inre = (np.pi*d2**2)/4     # Inre tvärsnittsarea
delta_huvud = 0.4*d1/(E_standard*A_skruv)
delta_mutter = 0.5*d1/(E_standard*A_skruv_inre) + 0.4*d1/(E_standard*A_skruv)

cs_inverse = l1/(E_standard*A_skruv) + l2/(E_standard*A_skruv_inre) + delta_huvud + delta_mutter
cs = 1/cs_inverse                  # Skruvens styvhet
ck = (Ek * A_ekv) / Lk             # Hylsans (underlagets) styvhet

# Lastfaktor och minsta förspänning (F_k > 0 för att undvika glapp)
phi = ck/(cs+ck)       # = 1 - lastfaktorn (andel av yttre last som avlastar underlaget)
phi2 = cs/(cs+ck)      # lastfaktorn Phi (andel av yttre last som skruven tar)

F_0_min = phi * Fn_drag_max
print("minsta förspänning", F_0_min * 1e-3, "kN")

# Kontaktytor: skruvskalle-bricka, bricka-övre fläns, övre-undre fläns,
# undre fläns-bricka, bricka-mutter, gängkontakt
# H = 4 Ra, kategori 5 (tryckbrickor, anliggningsytor), Ra = 1.6 mikrometer

# Total plastisk sättning [m]
delta_pl = (4e-6 + (2e-6)*5)

# Sättningskompenserad förspänningskraft
F_0_ny = F_0_min + delta_pl * (ck * cs) / (ck + cs)
print("Nödvändig förspänning inklusive sättning (F_0_ny):", F_0_ny * 1e-3, "kN")

# ---------------- Åtdragningsmoment ----------------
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
print("Moment, bästa fall (min friktion) [Nm]:", moment_min)
print("Moment, värsta fall (max friktion) [Nm]:", moment_max)