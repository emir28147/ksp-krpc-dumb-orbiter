import krpc
import time

conn = krpc.connect(name="telemetry_monitor")
vessel = conn.space_center.active_vessel

srf_frame = vessel.orbit.body.reference_frame
orb_frame = vessel.orbit.body.non_rotating_reference_frame

nav_frame = vessel.surface_reference_frame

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

def printtels():
    flight_srf = vessel.flight(srf_frame)
    flight_orb = vessel.flight(orb_frame)
    flight_nav = vessel.flight(nav_frame)
    orbit = vessel.orbit

    print("\033[H\033[J", end="") 
    print(
        f"================ TELEMETRY ================\n"
        f"STAGE   : {active_stage()} | THR: {vessel.control.throttle*100:5.1f}%\n"
        f"-------------------------------------------\n"
        f"PITCH   : {flight_nav.pitch:10.1f} deg\n"
        f"HEADING : {flight_nav.heading:10.1f} deg\n"
        f"ROLL    : {flight_nav.roll:10.1f} deg\n"
        f"-------------------------------------------\n"
        f"AGL     : {flight_srf.surface_altitude:10.1f} m\n"
        f"ASL     : {flight_srf.mean_altitude:10.1f} m\n"
        f"-------------------------------------------\n"
        f"TWR     : {get_twr(active_stage()):10.1f}\n"
        f"V_SRF   : {flight_srf.speed:10.1f} m/s\n"
        f"V_ORB   : {flight_orb.speed:10.1f} m/s\n"
        f"V_VERT  : {flight_srf.vertical_speed:10.1f} m/s\n"
        f"-------------------------------------------\n"
        f"APO     : {orbit.apoapsis_altitude:10.1f} m (T-{orbit.time_to_apoapsis:5.1f}s)\n"
        f"PERI    : {orbit.periapsis_altitude:10.1f} m (T-{orbit.time_to_periapsis:5.1f}s)\n"
        f"INCL    : {orbit.inclination * 57.2958:10.2f} deg\n"
        f"-------------------------------------------\n"
        f"ΔV TOT  : {vessel.delta_v:10.1f} m/s\n"
        f"ΔV STG  : {get_dv(active_stage()):10.1f} m/s\n"
        f"ΔV NEXT : {get_dv(next_stage()):10.1f} m/s\n"
        f"==========================================="
    )

while True:
    printtels()
    time.sleep(0.5)
