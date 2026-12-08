# Dirtlets
Dirtlets are little robots that are being designed to be a proof of concept SWARM to navigate, map, and score terrain for lunar and planetary bases for human expansion.

## What are Dirtlets?
Dirtlets are little robots designed to autonomously navigate, map, and record environmental conditions to collectively create a map of an area or multiple areas. They also use a leader election system based on a Health Score (HS) calculated from battery life, mobility, current location, and other metrics to determine which leader will transmit the gathered data back to the central computer.

## Rover Spinning

[![Dirtlets tracked rover render. Click to watch the spinning demo video.](Photos/rover_spin_preview.png)](https://github.com/RonTheRentalCop/Dirtlets/raw/main/Photos/rover_spin.mp4)

▶️ Click the image to watch the 15-second spin demo ([download the MP4](https://github.com/RonTheRentalCop/Dirtlets/raw/main/Photos/rover_spin.mp4)).

## Documentation

- [Rational](Rational.md): project rationale, design decisions, and swarm architecture.

- [Problems and Parts List](problems.txt): design problems, parts, costs, and current hardware options things I encountered that made me mad.

- [Build Documentation](Documentation-For-Building-and-other-problems.md): assembly, wiring, safety, testing, and design revisions. But to be honest, it lacks much of the building as of now.

- [3D-Printable Tank Chassis](Documentation-For-Building-and-other-problems.md#3d-printable-tank-chassis-v3): photos of the tracked rover design, with the printable STL parts in [rover_chassis/stl](rover_chassis/stl).

- [ESP32 Setup](ESP32_Setup.md): ESP32 development and hardware setup notes. Helps with setting up data transmission and just tinkering with your stuff.

- [MicroPython Firmware](firmware/micropython/motor_controller/README.md): how to upload the active motor-controller files, send UDP commands, and run the light test.

- [Depth Nav](Core/depth-nav/README.md): camera-only obstacle avoidance using an AI depth model, a trainer GUI, and the recorded training dataset.

- [AI Use Log](AI-Use-Log.md): every use of AI in this project, with the prompts and what was used.

- [Log Book](Log-Book.txt): dated project progress and decisions. More professional logging of information and direction than my problems file. 

- [Photos](Photos): All photos used in various documentation surrounding the project

## Sponsors

Dirtlets is a student project built by Spy Pigeon Studios. My school gave me a $200 grant to get started, and sponsors cover the rest: two more rovers for swarm testing, solar charging, and a quadcopter scout.

### Funding progress

**Goal: $1,000 · Raised from sponsors: $0** (plus the $200 school grant)

Every dollar in and every part bought is tracked in [FUNDING.md](FUNDING.md).

| Contributor | Type | Amount |
|---|---|---|
| West Linn High School | Grant | $200 |
| *Your company here* | | |

### How to sponsor

- **Donate:** [buymeacoffee.com/spypigeonstudios](https://buymeacoffee.com/spypigeonstudios)
- **Checks, invoices, or parts donations:** email Owner@SpyPigeonStudios.com
- Receipts are provided on request.

**Sponsors are featured:**
- Here, on the project's GitHub page, with your logo and a link
- At the start and end of my YouTube build videos ([@OpenDoorEngineering](https://www.youtube.com/@OpenDoorEngineering))
- In every YouTube and TikTok video description
- On the robots and on my science fair display (larger sponsorships)

| Tier | Contribution | Recognition |
|---|---|---|
| Parts Sponsor | Donated parts (sensors, boards, motors, filament) | Logo and link here, part credited in the build docs, thank-you in the next video |
| Supporter | $20–$75 | Name and link here and in video descriptions |
| Bronze | $75–$150 | All of the above, plus logo on video end screens |
| Silver | $150–$300 | All of the above, plus logo at the start of videos, on the robots, and on the fair board |
| Gold | $300+ | All of the above, plus a dedicated thank-you segment and a results report after the fair |

### Thank you to our sponsors

A big thank you to [PCBWay](https://www.pcbway.com/) for supporting Dirtlets and helping make this project possible.

<a href="https://www.pcbway.com/"><img src="Photos/pcbway_logo.svg" alt="PCBWay" width="260"></a>

*Your logo could be here!*
