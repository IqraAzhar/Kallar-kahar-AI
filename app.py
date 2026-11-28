from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
app = FastAPI(
    title="KallarGrid AI",
    version="6.0.0",
    description="Scenario-based smart microgrid energy management prototype."
)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class DispatchInput(BaseModel):
    solar_kw: float = Field(ge=0, le=100000)
    wind_kw: float = Field(ge=0, le=100000)
    load_kw: float = Field(ge=0, le=100000)
    ev_demand_kw: float = Field(ge=0, le=100000)
    battery_soc: float = Field(ge=0, le=100)
    battery_capacity_kwh: float = Field(gt=0, le=1000000)
    grid_available: bool = True

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "ok", "application": "KallarGrid AI", "version": "6.0.0"}

@app.post("/api/dispatch")
def dispatch(x: DispatchInput):
    # One simulation step represents 15 minutes (0.25 hours).
    dt_hours = 0.25
    renewable = x.solar_kw + x.wind_kw
    community_load = x.load_kw
    ev_demand = x.ev_demand_kw

    battery_energy_kwh = x.battery_capacity_kwh * x.battery_soc / 100.0
    reserve_kwh = x.battery_capacity_kwh * 0.20
    upper_kwh = x.battery_capacity_kwh * 0.95
    discharge_limit_kw = min(100.0, max(0.0, (battery_energy_kwh - reserve_kwh) * 0.92 / dt_hours))
    charge_limit_kw = min(100.0, max(0.0, (upper_kwh - battery_energy_kwh) / dt_hours))

    renewable_to_load = min(renewable, community_load)
    deficit = max(0.0, community_load - renewable_to_load)
    surplus = max(0.0, renewable - renewable_to_load)

    battery_power = 0.0
    battery_action = "STANDBY"
    grid_import = 0.0
    grid_export = 0.0

    if deficit > 0:
        battery_power = min(deficit, discharge_limit_kw)
        if battery_power > 0:
            battery_action = "DISCHARGING"
        remaining = deficit - battery_power
        if x.grid_available:
            grid_import = remaining
    else:
        battery_power = min(surplus, charge_limit_kw)
        if battery_power > 0:
            battery_action = "CHARGING"
        surplus_after_charge = surplus - battery_power

    community_grid_served = grid_import
    community_served = renewable_to_load + (battery_power if deficit > 0 else 0) + community_grid_served
    unserved = max(0.0, community_load - community_served)
    served_pct = 100.0 if community_load == 0 else min(100.0, community_served / community_load * 100.0)

    # EV charging is treated as flexible demand and receives renewable surplus after battery charging.
    ev_available = max(0.0, surplus - battery_power) if deficit <= 0 else 0.0
    ev_served = min(ev_demand, ev_available)
    remaining_surplus = max(0.0, surplus - battery_power - ev_served)
    if x.grid_available and deficit <= 0:
        grid_export = remaining_surplus

    new_battery_energy = battery_energy_kwh
    if battery_action == "CHARGING":
        new_battery_energy = min(upper_kwh, battery_energy_kwh + battery_power * dt_hours * 0.92)
    elif battery_action == "DISCHARGING":
        new_battery_energy = max(reserve_kwh, battery_energy_kwh - battery_power * dt_hours / 0.92)
    new_soc = new_battery_energy / x.battery_capacity_kwh * 100.0

    if not x.grid_available and unserved > 0:
        recommendation = "Grid outage: community demand exceeds renewable supply and safe battery discharge. Preserve the remaining reserve and defer EV charging."
    elif deficit > 0:
        recommendation = "Renewables are below community demand. The controller dispatches available battery energy first, then imports the remaining deficit from the grid if connected."
    elif surplus > 0 and ev_served < ev_demand:
        recommendation = "Renewable surplus is available. Battery charging is prioritized; use remaining surplus for flexible EV charging or grid export."
    elif surplus > 0:
        recommendation = "Renewable generation covers community demand. Surplus is allocated to battery charging and then flexible EV charging or grid export."
    else:
        recommendation = "Renewable generation is closely matched to community demand. Battery remains on standby."

    return {
        "renewable_to_load_kw": round(renewable_to_load, 2),
        "curtailed_kw": round(max(0, remaining_surplus - grid_export), 2),
        "unserved_energy_kwh": round(unserved * dt_hours, 2),
        "renewable_generation_kw": round(renewable, 2),
        "solar_generation_kw": round(x.solar_kw, 2),
        "wind_generation_kw": round(x.wind_kw, 2),
        "community_load_kw": round(community_load, 2),
        "ev_demand_kw": round(ev_demand, 2),
        "battery_action": battery_action,
        "battery_power_kw": round(battery_power, 2),
        "grid_import_kw": round(grid_import, 2),
        "grid_export_kw": round(grid_export, 2),
        "ev_served_kw": round(ev_served, 2),
        "new_battery_soc": round(new_soc, 2),
        "community_load_served_pct": round(served_pct, 2),
        "unserved_load_kw": round(unserved, 2),
        "grid_status": "CONNECTED" if x.grid_available else "OUTAGE",
        "recommendation": recommendation
    }


@app.post("/api/stress-test")
def stress_test(x: DispatchInput):
    """Compare the same operating point with grid connected and during an outage."""
    connected = dispatch(x.model_copy(update={"grid_available": True}))
    outage = dispatch(x.model_copy(update={"grid_available": False}))
    return {
        "connected": connected,
        "outage": outage,
        "resilience_gap_pct": round(
            connected["community_load_served_pct"] - outage["community_load_served_pct"], 2
        ),
        "outage_unserved_kw": outage["unserved_load_kw"],
        "outage_load_served_pct": outage["community_load_served_pct"],
        "grid_import_avoided_kw": connected["grid_import_kw"],
        "assessment": (
            "Critical: the selected renewable and storage resources cannot fully meet community demand during a grid outage."
            if outage["unserved_load_kw"] > 0 else
            "Resilient for this single 15-minute test point: modeled community demand is fully served without grid import."
        )
    }
