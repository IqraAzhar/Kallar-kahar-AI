# KallarGrid AI – Professional Prototype v5.0

**Team:** GridMinds  
**Use case:** Community-scale smart microgrid and resilience scenario analysis for Kallar Kahar, Pakistan.

## What's new in v5.0
- Retains editable solar/wind installed capacities and operating output levels.
- Retains community demand, EV charging demand, battery SoC/capacity and grid-availability controls.
- Uses a FastAPI dispatch engine for a transparent 15-minute baseline dispatch.
- Adds a grid-outage stress test that compares the same operating point with grid connected and disconnected.
- Adds CSV export of the selected scenario and (if run) outage stress-test results.
- Corrects surplus allocation so EV charging and grid export do not count the same renewable energy twice.
- Adds clearer report notes identifying the model and data limitations.

## Run on Windows
1. Extract the ZIP to a normal folder.
2. Open that folder in File Explorer.
3. Click the address bar, type `cmd`, and press Enter.
4. Run `python -m pip install -r requirements.txt`.
5. Run `python -m uvicorn app:app`.
6. Keep the terminal window open and visit `http://127.0.0.1:8000` in Chrome.

To stop the local server, click the terminal window and press `Ctrl+C`.

## Recommended demo sequence
1. Start with the default scenario and point out installed capacity versus modeled output.
2. Increase solar capacity and show the generation and dispatch update.
3. Increase community load to create a deficit; explain battery discharge and grid import.
4. Switch off grid availability to simulate an outage; explain any unserved load.
5. Run **Grid resilience stress test** to compare grid-connected and outage coverage.
6. Export the scenario report CSV.

## Dispatch assumptions
- Each dispatch represents 15 minutes (0.25 h).
- Community demand is served first by renewable generation.
- Battery discharge is limited to 100 kW and a protected 20% energy reserve.
- Battery charging is limited to 100 kW and a 95% operating ceiling.
- Battery charge/discharge efficiency is modeled as 92%.
- Renewable surplus charges the battery first, then serves flexible EV charging; remaining surplus may be exported if the grid is available.
- Grid import serves any remaining community deficit when grid-connected.
- The stress test is a pair of single-step operating-point simulations, not a full-day reliability study.

## Technical honesty / current limitations
This is a **rule-based baseline simulation**. It does not yet contain a trained PPO reinforcement-learning policy, live sensors, utility/SCADA integration, verified real-time telemetry, or validated historical Kallar Kahar datasets. The dashboard's daily profile is illustrative and scaled to the selected scenario. The stress-test result describes only the selected 15-minute operating point. Do not present these outputs as measured field performance.

## Project files
- `app.py` – FastAPI endpoints and dispatch calculations
- `static/index.html` – responsive dashboard and client-side charts/controls
- `requirements.txt` – Python dependencies
- `data/README.txt` – dataset integration notes
- `SUBMISSION_DRAFT.md` – updated hackathon summary


## Version 4.0 visual update
- Refined premium visual styling, hover/focus states, responsive spacing, and sidebar active-section tracking.
- Existing dispatch, grid-outage stress test, CSV export, and scenario controls are preserved.
- This remains a transparent rule-based simulation prototype; it is not a trained PPO policy or a live grid controller.

## V6 Live Simulation
Open **Live Simulation** in the sidebar, then Start. Each update advances 15 simulated minutes; speed controls wall-clock delay between API calls. Solar follows a synthetic daylight curve (configured output is peak), wind varies deterministically around its configured output, and demand has morning/evening peaks. Battery SoC carries forward. The default daily outage is 18:00–20:00; manual outage can also be injected. Restore manual grid does not override the daily outage or a disabled baseline grid. Pause allows an in-flight interval to finish. Reset clears history and captures new configuration on next start. History is browser-local, lost on reload, and exportable as CSV. No weather feed, telemetry, or trained AI. The existing dispatch policy is unchanged.
