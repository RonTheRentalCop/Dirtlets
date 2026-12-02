# Dirtlets
Dirtlets are little robots that are being designed to be a proof of concept SWARM to navigate, map, and score terrain for lunar and planetary bases for human expansion.

## What are Dirtlets?
Dirtlets are little robots designed to autonomously navigate, map, and record environmental conditions to collectively create a map of an area or multiple areas. They also use a leader election system based on a Health Score (HS) calculated from battery life, mobility, current location, and other metrics to determine which leader will transmit the gathered data back to the central computer.

## Rover Spinning

<video src="Photos/rover_spin.mp4" controls muted playsinline width="720">
  Rover spinning demonstration.
</video>

If the video does not play inline, [watch it directly](Photos/rover_spin.mp4).

## Documentation

- [Rational](Rational.md): project rationale, design decisions, and swarm architecture.

- [Problems and Parts List](problems.txt): design problems, parts, costs, and current hardware options things I encountered that made me mad.

- [Build Documentation](Documentation-For-Building-and-other-problems.md): assembly, wiring, safety, testing, and design revisions. But to be honest, it lacks much of the building as of now.

- [3D-Printable Tank Chassis](Documentation-For-Building-and-other-problems.md#3d-printable-tank-chassis-v3): photos of the tracked rover design, with the printable STL parts in [rover_chassis/stl](rover_chassis/stl).

- [ESP32 Setup](ESP32_Setup.md): ESP32 development and hardware setup notes. Helps with setting up data transmission and just tinkering with your stuff.

- [MicroPython Firmware](firmware/micropython/motor_controller/README.md): how to upload the active motor-controller files, send UDP commands, and run the light test.

- [Depth Nav](Core/depth-nav/README.md): camera-only obstacle avoidance using an AI depth model, a trainer GUI, and the recorded training dataset.

- [Log Book](Log-Book.txt): dated project progress and decisions. More professional logging of information and direction than my problems file. 

- [Photos](Photos): All photos used in various documentation surrounding the project
