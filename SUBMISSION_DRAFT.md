# KallarGrid AI – Hackathon Submission Draft (v5.0)

**Team:** GridMinds  
**Track:** Open Innovation  
**Project:** KallarGrid AI – Intelligent Microgrid Energy Management & Grid Resilience System

## Problem
Community-scale energy systems combining renewable generation, battery storage, flexible EV demand and unreliable grid supply need coordinated energy allocation. During a grid outage, operators need to understand how much demand can be supported by local generation and storage.

## Prototype
KallarGrid AI is a browser-based scenario-analysis prototype backed by a FastAPI dispatch engine. Users can vary installed solar and wind capacities, modeled renewable output, community demand, EV charging demand, battery state of charge/capacity and grid availability. The system estimates battery action, grid import/export, EV demand served, community load coverage and unserved demand for a 15-minute operating interval.

## Version 3.0 additions
- Grid-outage stress test comparing the same operating point under grid-connected and outage conditions.
- Scenario report export in CSV format.
- Transparent dispatch assumptions and model/data limitations.
- Corrected renewable-surplus allocation to avoid double-counting EV charging and export.

## Innovation pathway
The current release establishes an explainable baseline against which a trained PPO reinforcement-learning policy can later be evaluated. A future research phase can compare baseline and PPO policies using validated time-series data, reward design, constraint handling and metrics such as load-served ratio, renewable utilization, battery cycling and grid dependence.

## Current technical status and limitations
The current dispatch controller is **rule-based**, not a trained AI/RL policy. The application is not connected to live sensors, meters, SCADA or the utility grid. The chart is illustrative; no measured historical Kallar Kahar dataset is bundled. The outage test evaluates one selected 15-minute point and is not a full-day reliability assessment. These limitations should be stated clearly during judging.

## Demo flow
1. Change installed solar capacity and output level.
2. Adjust community and EV demand.
3. Observe battery charge/discharge and grid exchange.
4. Toggle grid availability to simulate an outage.
5. Run the resilience stress test and compare service coverage.
6. Export the scenario report CSV.
