#Main
import machine
from machine import Pin, I2C
import math
from time import sleep_ms


#i2c setup

i2c = I2C(sda=Pin(21), scl=Pin(22), freq=100000)
print([hex(a) for a in i2c.scan()])


#drivers senseurs

import i2c_helpers
import bmm150
from MPU6050 import MPU6050

#drivers moteur
from pca9685 import PCA9685Driver


# senseurs

# Réveiller le BMM150
i2c.writeto_mem(0x13, 0x4B, bytes([0x01])) #aide de claude
sleep_ms(10)

bmm = bmm150.BMM150(i2c) #0x13

mpu = MPU6050(bus=i2c) #0x68

p = PCA9685Driver(bus=i2c)

#presets servos


#- `servo_set_angle(chan, angle)`: Set servo angle assuming 0° corresponds to 1ms pulse and 180° to 2ms pulse.
p.set_pwm_frequency(1200)
p.set_pwm_dc_percent(1, 60)
p.servo_set_angle(1, 180)
p.servo_set_angle_custom(0,180,0.5,2.60)

#ARM INFO

#épaule à coude
b = 16 #(cm)
c = 14.8 #(cm)

#Servo parameters

def servA(angle=0, chan=0, low=0.5, hi=2.60):
    return p.servo_set_angle_custom(chan,angle,low,hi)
def servB(angle=0, chan=1, low=0.5, hi=2.60):
    return p.servo_set_angle_custom(chan,angle,low,hi)
def servC(angle=0, chan=2, low=0.5, hi=2.60):
    return p.servo_set_angle_custom(chan,angle,low,hi)

def servset0():
    servA()#coude
    servB()#épaule
    servC()#rotation du bras


        # Magneto BMM DATA
        

def get_mag(inc):
    sleep_ms(100)
    bmm.measurements
    mx, my, mz, _ = bmm.measurements
    #print(f"MAG : x: {mx}uT, y: {my}uT, z:{mz}uT")
    if inc == "yaw":
        yaw = math.atan2(my, mx) * 180 / math.pi
        if yaw < 0:
            yaw += 360
        return yaw
    elif inc == "pitch":
        pitch = 90 - (math.atan2(mz, math.sqrt(mx**2 + my**2)) * 180 / math.pi)
        return pitch

        # Gyroscope Data

def get_gyro():
    sleep_ms(100)
    mpu.read_angle()
    rads = mpu.read_angle()
    radx = rads["x"]
    rady = rads["y"]
    degx = radx*180/math.pi
    degy = rady*180/math.pi
    #if degx > 90:
        #degx = degx-90
    #if degy > 90:
        #degy = degy - 90
    return degx# , degy

#mouvement basé sur la position réelle

def get_angles(ech=5):
    As = []
    Bs = []
    Cs = []
    for x in range(ech):
        Cs.append(get_mag("yaw"))
        print(Cs)
        Bs.append(get_mag("pitch"))
        print(Bs)
        As.append(180 - get_mag("pitch") - get_gyro())
        print(As)
    print("angles reçues")
    return {"C": (sum(Cs)/len(Cs)) , "B": (sum(Bs)/len(Bs)) , "A": (sum(As)/len(As))}



saved_checkpoints = {"servA": [],
                     "servB": [],
                     "servC": []}



def checkpoint(A=45, B=60, C=0):
    servA(A)
    servB(B)
    servC(C)
    sleep_ms(2000)
    
    angles = get_angles()
    #coos = {"servA": [A, angles["A"]], "servB": [B, angles["B"]], "servC": [C, angles["C"]]}
    
    global saved_checkpoints
    saved_checkpoints["servA"].append(angles["A"])
    saved_checkpoints["servB"].append(angles["B"])
    saved_checkpoints["servC"].append(angles["C"])
    
    return

#def mto(A, B, C, incer): #à terminer pour faire un mouvement dans l'inconnu
    
# écrire les données cueillies dans deux fichiers; fichier de calibration ; fichier exp


calib_name = 'calib.txt'
exp_name = 'exp.txt'

def writeto(file, data):
    with open(file, 'w') as f:
        f.write(str(data))
    print("Données écrites")
    
def ecart_type(valeurs):
    n = len(valeurs)
    moyenne = sum(valeurs) / n
    variance = sum((x - moyenne) ** 2 for x in valeurs) / n
    return variance ** 0.5

def get_incert(rep, filedest=calib_name):
    checkpoint()
    global saved_checkpoints
    print(saved_checkpoints)
    for x in range(rep):
        sleep_ms(500)
        
        servA(56)#coude
        servB(45)#épaule
        servC(35)#rotation du bras
        
        sleep_ms(500)
        
        checkpoint()
        
        print(saved_checkpoints)
    ecarts = []
    
    for dataset in saved_checkpoints:
        ecarts.append(ecart_type(saved_checkpoints[dataset]))
    saved_checkpoints["incert"] = (float(sum(ecarts)*3))
    writeto(filedest, (saved_checkpoints))
    
    #clairer les checkpoints
    
    saved_checkpoints = {"servA": [],
                         "servB": [],
                         "servC": []}
    return float(sum(ecarts)*3) #ici est le calcul pour avoir l'incertitude entre les données prises avec les mêmes conditions

def

#action

#calibration des données attendues à nnue

print(get_incert(2))

print("\n #### S'IL VOUS PLAIT, METTEZ DU POIDS POUR LE TEST ###\n")

input("Pesez sur enter quand vous êtes prêt\n")

print(get_incert(2, exp_name))


