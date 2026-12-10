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