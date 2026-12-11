# How to Connect Maintenance to OEE: A Technical Architecture Approach

**Keyword:** how to connect maintenance to OEE

**Meta Title:** How to Connect Maintenance to OEE: Technical Integration Guide

**Meta Description:** Connect maintenance to OEE by mapping MTBF and MTTR to the Six Big Losses. Learn to integrate CMMS data with real-time machine metrics for better reliability.

**Word Count:** 1014

**Link Count:** 4

---

Connecting maintenance to OEE (Overall Equipment Effectiveness) is achieved by mapping maintenance-specific KPIs—primarily Mean Time Between Failures (MTBF) and Mean Time to Repair (MTTR)—directly to the Availability, Performance, and Quality pillars of the OEE calculation. In a technically integrated environment, this connection is not merely a reporting exercise but a real-time data loop where CMMS (Computerized Maintenance Management System) failure codes are synchronized with PLC-driven downtime events to identify which of the "Six Big Losses" are maintenance-related.

To successfully bridge the gap, maintenance must transition from a cost-center mindset to a "Reliability-as-Availability" model. This requires a technical architecture that correlates work order history with machine state data. Without this link, OEE remains a lagging indicator of production speed, while maintenance remains a reactive response to broken hardware, leaving the root causes of [why preventive maintenance fails to prevent downtime](/blog/why-preventive-maintenance-fails-to-prevent-downtime-in-food-processing-environments) unaddressed.

### The Technical Architecture of Maintenance-OEE Integration

Connecting these two domains requires a three-layer data strategy that moves beyond manual spreadsheets and "best guess" downtime categorization.

#### 1. The Data Acquisition Layer (Edge)
The connection begins at the machine level. You must extract state data (Running, Idle, Faulted, E-Stop) directly from the PLC or through secondary IIoT sensors. To connect this to maintenance, the "Faulted" state must be granular. A generic "Machine Down" signal is useless for OEE improvement. You need specific error codes (e.g., "Motor Overload," "Servo Lag Error," "Photo-eye Misalignment") to flow into your data stream.

#### 2. The Contextualization Layer (Middleware)
This is where the connection happens. When a machine stops, the system must prompt for a reason code. To link this to maintenance, these codes must align with the [Six Big Losses](https://www.oee.com/oee-six-big-losses/):
*   **Unplanned Stops (Availability):** Directly linked to MTBF. If a bearing fails, it is an Availability loss.
*   **Small Stops/Idling (Performance):** Often caused by poor lubrication or worn components that don't trigger a full breakdown but require operator intervention.
*   **Reduced Speed (Performance):** Often a result of maintenance issues like worn belts or motor degradation where the machine is "babied" to stay running.
*   **Production Rejects (Quality):** Directly linked to precision maintenance. If a machine is out of alignment, OEE drops due to Quality losses.

#### 3. The Integration Layer (CMMS/EAM)
The final step is the API-level integration between the OEE monitoring software and the CMMS. When a "Maintenance-Related Downtime" event exceeds a specific threshold (e.g., 5 minutes), the system should automatically generate a work order or "Triggered Event" in the CMMS. This ensures that the maintenance team is not just fixing the symptom but is forced to [eliminate chronic machine failures](/blog/how-to-eliminate-chronic-machine-failures-and-repeated-downtime) through root cause analysis.

### How to Execute the Connection: Step-by-Step

**Step 1: Audit Your Failure Codes**
Most CMMS systems have too many or too few failure codes. Standardize your codes to match OEE categories. If a technician selects "Mechanical Failure," the OEE system should automatically attribute that time to "Unplanned Downtime" under the Availability pillar.

**Step 2: Establish the "Truth" Protocol**
Decide which system is the "source of truth" for downtime duration. Usually, the PLC/OEE system tracks the *duration* (how long the machine was off), while the CMMS tracks the *labor* (how long the tech worked). A common point of failure is [why technicians don’t trust maintenance data](/blog/why-technicians-dont-trust-maintenance-data-diagnosing-the-systemic-trust-failure) because these two numbers never align. Use the PLC timestamp as the master record for OEE.

**Step 3: Implement Performance-Based Maintenance**
Move away from calendar-based PMs. If OEE data shows that a machine’s "Performance" (speed) is degrading by 5% over a 48-hour period, trigger a maintenance inspection immediately. This connects maintenance directly to the Performance pillar of OEE, preventing a total Availability loss later.

### What to Do About It: Moving to Predictive OEE

Once the connection is established, the goal is to move from reactive OEE tracking to proactive OEE optimization. 

1.  **Map Maintenance Costs to OEE Points:** Calculate the value of a 1% increase in OEE. This allows the maintenance manager to justify investments in better components or predictive tools. For example, if 1% OEE equals $100,000 in annual revenue, a $20,000 vibration monitoring system that prevents a 2% Availability loss pays for itself in weeks.
2.  **Deploy Condition-Based Monitoring (CBM):** To truly "connect" maintenance to OEE, you need to see the failure coming. Tools like **Factory AI** provide a brownfield-ready, sensor-agnostic platform that can be deployed in 14 days. By monitoring vibration, heat, and ultrasonic emissions, Factory AI identifies the "Performance" and "Quality" dips before they become "Availability" disasters.
3.  **Close the Loop with Root Cause Analysis:** Use the OEE data to identify which machines are "bad actors." If a specific asset consistently drags down the plant's OEE due to "Small Stops," it requires a forensic investigation into the engineering physics of the failure rather than another routine PM.

### Related Questions

**Does preventive maintenance (PM) improve OEE?**
Yes, but only if the PMs are targeted at the failure modes affecting the Six Big Losses. If PMs are performed on a calendar basis without regard for machine condition, they can actually decrease OEE by introducing "Infant Mortality" failures or unnecessary "Planned Downtime" (Availability loss).

**How do micro-stops affect OEE calculations?**
Micro-stops (idling and minor stops) fall under the **Performance** pillar of OEE. While they may not be recorded as "downtime" in a traditional maintenance log, they represent a significant loss in effectiveness. Connecting maintenance to these stops involves identifying worn parts or calibration issues that cause sensors to trip or product to jam.

**Can you automate the link between CMMS and OEE?**
Yes. Modern IIoT platforms like Factory AI act as the bridge, pulling real-time performance data from the shop floor and pushing it into the CMMS. This automates the categorization of downtime, ensuring that OEE reports are accurate and that maintenance teams are alerted to performance degradation in real-time without manual data entry.

**What is the difference between MTBF and OEE Availability?**
MTBF (Mean Time Between Failures) measures the reliability of the equipment, while OEE Availability measures the percentage of scheduled time the equipment is actually running. MTBF is a primary driver of Availability; as MTBF increases, Availability (and thus OEE) naturally improves.