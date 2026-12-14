That plan works. It's basically how many real lidar-odometry systems run: build a full reference map once, then track position by matching smaller, cheaper scans against it. Four things will decide whether it holds up.

## 1. Match each new scan against the map, not just the previous scan

A narrow forward sweep has fewer features than a full 360° scan. If you only compare it to the previous sweep, small errors pile up quickly.

The better approach is **scan-to-map**: the 360° scan at startup gives you a reference map, and every new partial sweep is aligned against that map, which keeps growing as you go.

- Most of the scenery in front of you is already in the map, so each match is anchored to something stable.
- The new sweep also adds the newly seen areas to the map.

slam_toolbox already works this way. Your gyro heading is a strong starting guess for each match.

## 2. Correct for motion during the sweep (deskewing)

If the rover moves while the servo sweeps, each reading was taken from a slightly different spot, so the scan comes out smeared or bent. To fix it:

- **Timestamp every reading** on the ESP32 together with the servo angle.
- Estimate the rover's motion during the sweep from gyro yaw and the timed-drive speed.
- Shift each point back to where it would have been from a single pose, for example the pose at the end of the sweep.

```python
for p in sweep:
    dt = t_end - p.t
    dtheta = gyro_yaw(t_end) - gyro_yaw(p.t)
    dx = speed_est * dt
    p.xy = rotate(p.xy, -dtheta) - [dx, 0]   # undo motion since this reading
```

The simpler alternative is to **drive slowly**. If the rover moves less than about 5 cm per sweep, the smear stays small enough that you can mostly ignore it at first. Do that first and add deskewing once things work.

## 3. Watch the match quality and fall back to a full scan

A narrow sweep fails in predictable places: open flat ground, a single long wall, or obstacles too far away. Track how good each match is, either the average leftover error after alignment or the fraction of points that lined up with the map. If quality drops below a threshold, the rover **stops and does a full 360° scan** to re-anchor itself.

Also do a full scan whenever a rover reaches a frontier goal. Exploration wants that anyway, since frontiers are where the new information is.

## 4. "Scan on a tilt": watch the scan plane

This depends on what you mean.

- **If you mean a narrower sweep in front** (like a windshield wiper, ±60°): no problem. Treat each one-way pass as one scan, and keep the angle range and number of readings the same every time.
- **If you mean tilting the scan downward**: be careful. 2D SLAM assumes the scan is horizontal. A downward-tilted scan hits the ground, and the hits move every time the rover pitches over a bump. A slope will then show up as a wall, and the position estimate will jump. Two ways to handle it:
  - **Alternate sweeps:** use level sweeps for localization and tilted sweeps for terrain only.
  - **Go 3D:** use the servo angle and the IMU's pitch and roll to turn each reading into a 3D point. Points well above the ground become obstacles in the 2D map. Ground points go into a height map for slope and crater detection. This is more work, but it's also the step toward real terrain mapping. **KISS-ICP** is a simple, well-regarded lidar-odometry library that handles 3D points and deskewing if you go that way.

## Putting it together

1. **Initialize:** do a full sweep at the base. Every rover starts in a known position, so they all share one coordinate frame.
2. **Travel:** drive slowly with forward sweeps, match each sweep against the map, and use the gyro for the heading guess.
3. **Low match quality:** stop and do a full sweep.
4. **At the goal:** do a full sweep, send the updated map to the base, and get the next frontier.
5. **Base station or another rover in view:** reset accumulated drift.

Which kind of tilt did you mean: a narrower horizontal sweep, or angling the scan down toward the terrain? The answer changes whether 2D slam_toolbox is enough or whether you should plan for the 3D point route.

Slam Library Reccomendation 

ROS 2 on a base-station laptop running slam_toolbox, with the m-explore packages for frontier exploration and map merging, and micro-ROS on each ESP32.
---

# Data Collection Review

*AI response (Claude, Anthropic), December 2026. Review of the Data Analysis Plan in Rational.md: what is wrong with the current data collection and how to improve it.*

## What is currently wrong

### 1. No test checks the engineering goal
The goal is to improve robustness and efficiency **compared to single-rover systems**, but every planned table (lidar error, speed, runtime, weather, rescue) measures a single rover's performance. No table compares the swarm with one rover, and none measures what happens when a rover fails. Without that comparison, the data can't say whether the goal was met.

### 2. Design criteria have no pass/fail targets
"Cost in USD", "Runtime MIN" and "Top Speed" are things you measure, not criteria. A criterion needs a number that decides success, such as runtime ≥ 30 min. Without targets, results can only be described, not judged as passing or failing.

### 3. Coverage is never measured
Mapping area efficiently is the main claim, but no table records how much area was mapped or how fast. You need coverage % against time for every run.

### 4. Ground truth only exists on the desk
The calibration box gives a known distance indoors. At the field sites (Douglas Park, lava tubes and others) there's nothing to compare the map against, so the field maps can't be scored for accuracy.

### 5. Results can't be traced to a version of the rover
Software and hardware will keep changing between trials. If a trial doesn't record which code version and hardware setup it used, you can't tell whether a better result came from a fix or from luck.

### 6. Weather and terrain are mixed into the results
Weather can't be controlled, which is fine. But if conditions aren't recorded and grouped, a bad result in snow and a good result on asphalt get averaged together, and the averages mean nothing.

### 7. Some sample sizes are too small for the claims
50 SLAM trials per platform is good. 10 coordination trials is not: with 10 trials, a 70% success rate has a confidence interval of roughly ±30%, which is too wide to support a claim.

### 8. No inferential statistics are chosen
The plan lists what to measure but no test to decide whether a difference is real.

### 9. Hand recording invites errors
Writing times and outcomes by hand during field runs leads to missed and inconsistent entries, especially during overnight sessions.

### 10. Smaller issues
- **Speed by GPS:** phone or module GPS is accurate to a few metres, which is too coarse at rover scale. Time a tape-measured distance instead, from video.
- **Runtime:** start and end time hide how the battery drains. Log battery voltage every few seconds through telemetry.
- **Rescue trials:** "can a rover get its friend unstuck" isn't repeatable unless the stuck setup is the same every time.
- **Predicted pie chart:** the percentages (41% stuck and so on) read like real results. Label them "expected."

## How to improve it

### A. Give every criterion a number
| Criterion | Target |
|---|---|
| Swarm mapping speed | 3 rovers reach 90% coverage ≥ 2× faster than 1 rover |
| Fault tolerance | ≥ 80% coverage still reached after 1 of 3 rovers is shut off mid-run (≈30% unit failure) |
| Leader failover | New leader within ≤ 5 s, no map data lost |
| Map accuracy | Landmark positions within ±10 cm (or ≤ 5% error) |
| Safety | 0 falls; ≤ 1 human intervention per hour |
| Runtime | ≥ 30 min per charge |
| Cost | ≤ $X per rover (set from the real build cost) |

### B. Add the two tables the goal needs
**Table 6: Swarm vs single-rover coverage**
| Trial | Date | Site | Terrain | Weather | Rovers (1/2/3) | Code version | Time to 50% (s) | Time to 90% (s) | Final coverage (%) | Overlap (%) | Interventions | Notes |

**Table 7: Failure tolerance**
| Trial | Site | Rovers at start | Rover shut off (ID) | Shut-off time (s) | Leader before → after | Failover time (s) | Final coverage (%) | Data lost (Y/N) | Notes |

Run each configuration the same number of times on the same course, from the same start box, with fully charged batteries.

### C. Make ground truth for the field sites
- Place 8–10 landmarks (cones or stakes) at each site and tape-measure the distances between them. Score map error from those landmarks.
- For larger Oregon sites, DOGAMI (Oregon Department of Geology and Mineral Industries) publishes public lidar elevation data that a map can be compared against.

### D. Log automatically
The central computer writes one CSV or JSON file per run with:
- the date, time and trial number;
- the code version (git commit hash) and the rover IDs and roles;
- coverage % every few seconds;
- each rover's battery voltage, leader changes and stop events (drop sensor, obstacle, watchdog);
- interventions, logged with one key press during the run.

The data tables are then generated from the log files, not filled in by hand.

### E. Treat conditions as groups
Record terrain and weather on every run, and compare results within the same condition (for example, swarm vs single rover, both on gravel and dry). Aim for at least 5 runs per configuration per condition. Report conditions with fewer runs as observations, not conclusions.

### F. Choose the statistics now
- **Time to coverage, map error, runtime:** mean ± standard deviation, and a t-test (or Mann-Whitney U if the data is skewed) for swarm vs single.
- **Success and failure rates** (map completed, rescue, falls): percentage with a 95% confidence interval, and a chi-square or Fisher's exact test between configurations.
- **Coverage over time:** line graph with one line per configuration, with error bands.

### G. Raise the counts where claims depend on them
- At least 20 runs each for swarm and single-rover coverage, across conditions.
- At least 10 forced-failure runs.
- At least 20 rescue attempts if rescue stays a claim; otherwise move it to future work.

### H. Back up the field trials with a simulation
Run the same swarm logic in a simple simulation with 1, 3, 5 and 10 rovers and random failures. It provides the scale-up data the physical runs can't. Then compare a few simulated runs against the real ones to show that the simulation matches reality.

---

# Comparing Dirtlets to Large NASA Rovers

*AI response (Claude, Anthropic), December 2026. How to compare a low-cost swarm with rovers that cost tens of millions of dollars or more.*

Don't compare against Perseverance directly. Compare the two architectures at your own scale: **one capable rover versus several cheap ones**. That's the actual question, and it can be tested with your own hardware.

## Three ways to build the baseline

1. **Same hardware: 1 Dirtlet vs 3 Dirtlets.** The rovers are identical and only the number changes. This is the cleanest experiment, because any difference comes from the swarm alone.
2. **Equal cost: one "big" rover vs the swarm.** Build one rover with the whole swarm's budget: the best sensors, a bigger battery, faster motors. Even simpler, give one Dirtlet every role module at once. That's the NASA approach at your scale: one expensive, capable machine against three cheap ones for the same money. It's also the comparison judges find most interesting.
3. **Simulation.** Model a big rover as faster, with better sensors, but a single point of failure, and run it against swarms of 3, 5 and 10. Tune the simulation's numbers from your real runs. This pushes the comparison further than the hardware can.

## Measure things that hold at any scale

Raw numbers like metres per hour favour big rovers. Normalized numbers show what the architecture does:

- **Area mapped per dollar**
- **Area mapped per watt-hour of battery**
- **Coverage after a failure.** One rover that dies maps 0% from then on, so the swarm's advantage shows up no matter what size the rovers are.
- **Time to coverage measured in body lengths**, if real rovers are mentioned at all

## Where NASA fits

Use NASA's rovers in the **rationale**, not the data: one expensive rover is a single point of failure, which is the problem Dirtlets solves. For a real-world comparison, cite **CADRE**. It's NASA testing the same idea, small cooperating rovers, at a scale much closer to Dirtlets. That makes this project a low-cost test of the idea NASA is betting on, not a competitor to Perseverance.

For the poster, a single sentence covers it: *"I can't test a $2 billion rover, so I tested the architecture: one capable rover versus a swarm of the same total cost."*
