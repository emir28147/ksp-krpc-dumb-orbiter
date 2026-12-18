import krpc
import time

conn = krpc.connect(name="jebediah automation systems")
vessel = conn.space_center.active_vessel
cons = conn.space_center

active_stage = lambda: vessel.control.current_stage
next_stage   = lambda: vessel.control.current_stage - 1

def get_dv(stage_no):
    try:
        return vessel.stage_at(stage_no).delta_v
    except Exception:
        return 0.0

def get_twr(stage_no):
    try:
        return vessel.stage_at(stage_no).twr
    except Exception:
        return 0.0

def twrstab(target):
    thr = "thrup" # thrup thrdown
    twr = get_twr(active_stage())
    
    if twr > target:
        thr = "thrdown"
    else:
        thr = "thrup"
    
    if thr == "thrup":
        vessel.control.throttle += 0.05
    if thr == "thrdown" and not vessel.control.throttle <= 0.1 :
        vessel.control.throttle -= 0.05
    #print(f"twr {twr} | thrust {thr} | throttle {vessel.control.throttle} | {active_stage()}")
    time.sleep(0.1)


def ap(pitch,heading,roll):
    vessel.auto_pilot.target_pitch_and_heading(pitch, heading)
    vessel.auto_pilot.target_roll = roll



def printtels():
    print(
        f"stage:{active_stage()} | " 
        f"AGL:{vessel.flight().surface_altitude}m | "
        f"ASL:{vessel.flight().mean_altitude}m | "
        f"ΔV total:{vessel.delta_v} | "
        f"ΔV stage:{get_dv(active_stage())} | "
        f"ΔV next stage:{get_dv(next_stage())} | \n"
    )

printtels()


###############################################################


vessel.control.rcs = False
vessel.control.sas = False
#vessel.control.sas_mode = cons.SASMode.stability_assist

print(f"sas {vessel.control.sas}\n")


for i in range(5,-1,-1):
    print(f"Launch in {i} seconds")
    time.sleep(1)

vessel.control.activate_next_stage()    
vessel.control.throttle = 1.0
print("main engine engaged")
time.sleep(1)
vessel.control.activate_next_stage()

print("SRB's engaged")
print("Liftoff!!! (probably)")

vessel.control.sas = False 
vessel.auto_pilot.engaged = True

while vessel.flight().surface_altitude < 151:
    twrstab(1.6)
    ap(90,90,90)
print("roll program engaged")
stag = active_stage()
while vessel.flight().mean_altitude < 25000:
    if vessel.resources.amount('SolidFuel') < 17 and stag == active_stage():
        vessel.control.activate_next_stage() #srb's
        print("SRB's out")
    twrstab(1.6)
    ap(80,90,90)


vessel.control.throttle = 0.0

#right now the vehicle has 42 km of ApA the code after that should get the apoapsis to 80-90 kilometers
print("MECO waiting for the apoapsis burn")
while vessel.flight().mean_altitude < 35000:
    time.sleep(0.05)
    ap(70,90,90)



time.sleep(1)

print("starting the apoapsis burn")

while vessel.orbit.apoapsis_altitude < 90000:
    ap(70,90,90)
    vessel.control.throttle = 0.6
    time.sleep(0.05)

vessel.control.throttle = 0.0
print(f"end of the apoapsis burn | thr {vessel.control.throttle}")
vessel.auto_pilot.engaged = False
print("AP disabled")
vessel.control.sas = True
time.sleep(0.2)

print(f"SAS enabled: {vessel.control.sas} | {vessel.control.sas_mode}")


vessel.control.activate_next_stage() #fairings
print("fairings deployed")
time.sleep(2)
for ant in vessel.parts.antennas:
    if ant.deployable:                            #antennas
        ant.deployed = True
print("antennas deployed")
for panel in vessel.parts.solar_panels:
    if panel.deployable:  
        panel.deployed = True                     # solar arrays
print("solar arrays active")         

vessel.control.sas_mode = cons.SASMode.prograde
print(f"SAS enabled: {vessel.control.sas} | {vessel.control.sas_mode}")
if vessel.control.sas_mode != cons.SASMode.prograde:
    vessel.control.sas_mode = cons.SASMode.prograde

print("orbit burn program engaged")

throt = 0
while vessel.orbit.apoapsis_altitude - vessel.orbit.periapsis_altitude > 500:
    if get_dv(active_stage()) < 1:
        time.sleep(0.3)
        vessel.control.activate_next_stage()
    if vessel.orbit.periapsis_altitude > 0:
        if vessel.orbit.time_to_apoapsis < 15:
            throt += 0.05
        else:
            throt -= 0.05
    elif vessel.orbit.time_to_apoapsis < 35:
        throt += 0.05
    else:
        throt -= 0.05
    vessel.control.throttle = throt = max(0.0, min(1.0, throt))
    time.sleep(0.1)

print("orbit burn program disengaged")
vessel.control.throttle = 0

if vessel.control.sas_mode != cons.SASMode.anti_radial:
    vessel.control.sas_mode = cons.SASMode.anti_radial

print(f"SASMode : {vessel.control.sas_mode}")

for eng in vessel.parts.engines:
    if eng.active:
        eng.active = False
        print(f"motor: {eng.active}")

print(
    f"T+ {vessel.met:.1f}s | "
    f"APO: {vessel.orbit.apoapsis_altitude:.1f}m | "
    f"PERI: {vessel.orbit.periapsis_altitude:.1f}m | "
    f"DIFF: {vessel.orbit.apoapsis_altitude - vessel.orbit.periapsis_altitude:.1f}m | "
    f"ECC: {vessel.orbit.eccentricity:.5f} | "
    f"INCL: {vessel.orbit.inclination * 57.2958:.2f}° | "
    f"PERIOD: {vessel.orbit.period / 60:.1f}m | "
    f"REM ΔV: {vessel.delta_v:.1f}m/s (Stg {active_stage()}: {get_dv(active_stage()):.1f}m/s)"
)


print("end of the program")

