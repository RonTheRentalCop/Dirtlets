# AI Use Log

This log records every use of AI in the Dirtlets project, following the Regeneron ISEF guidance "Use of generative AI to support a research project" (Society for Science, Oct 2025). My research plan, rationale, abstract, and papers were written by me without AI.

## Code written with AI help, ranked from most to least AI

Score: 5 = mostly written by AI, 1 = AI only fixed small mistakes, 0 = no AI.

| Rank | File | AI score | What AI did | Status |
|---|---|---|---|---|
| 1 | `Core/depth-nav/depth_nav.py` | 5 | AI heavily assisted the scripting and logic. Some of the logic and design is mine. | Scrapped. The depth model idea is no longer part of the project. |
| 2 | `Simulation/sim.py` | 4 | Claude generated large portions of the initial simulation code. I am fine-tuning it and changing it for accuracy against my real-world rover testing. | In use, being revised |
| 3 | `Core/joystick_server.py` | 4 | Claude generated the GUI and server code. I designed the movement logic based on joystick input. | In use |
| 4 | `Core/autonomous_navigation.py` | 4 | Code generation by Claude. | In use |
| 5 | `startup.py` | 4 | The menu, key handling, and video renderer were rewritten with Claude. The video-to-ASCII idea is based on https://github.com/davidumoru/ascii-render | In use |
| 6 | `Core/Lidar_3d_map_test.py` | 3 | The initial logic and parts are mine. Claude generated the revisions. | In use |
| 7 | `Core/depth-nav/trainer_gui.py` | 2 | Small scripting mistakes and troubleshooting. | Scrapped with the depth model |
| 8 | `RC Website/driver_server.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 9 | `RC Website/main.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 10 | `RC Website/robot_server.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 11 | `firmware/micropython/motor_controller/motor.py` | 2 | Small scripting mistakes and troubleshooting while fixing shorted electronics. | In use |
| 12 | `firmware/micropython/motor_controller/lidar.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 13 | `firmware/micropython/motor_controller/wifi.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 14 | `firmware/micropython/motor_controller/config.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 15 | `firmware/micropython/send_command.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 16 | `Core/Object-Detection-test.py` | 0 | No AI yet. All current code is mine. The disclaimer is kept because I will most likely use AI on it later. | In use |

Every other code file in the project was written by me without AI and says so in its header.

## Other AI use

| Date | Tool | What I used it for | Where it is now |
|---|---|---|---|
| 2026 | Claude (Anthropic) | Recolored my swarm flowchart (#1) into Martian colors. | Removed from the project Dec 8, 2026 |
| 2026 | OpenAI | Test images of possible paint styles and previews for the rover. | Never part of the project |
| 2026 | | System Overview / Data Flow infographic. | Removed from the project Dec 8, 2026 |
| 2026 | LLM | Reviewed my parts list and firmware plan to find problems I had not thought of (Procedure step "Choice #1"). | Advice only |
| Nov 2026 | Claude (Anthropic) | Advice on lidar scan-to-map SLAM and a SLAM library recommendation. Saved in `HelpfulAIResponses.md`. | Advice only |
| 2026 | Git AI in my editor | Wrote some of the git commit messages. | Commit history |
| Oct 2026 | Depth Anything V2 Small (pretrained model) | Used as a tool to estimate depth from the camera for obstacle avoidance. | Scrapped |
| Dec 8, 2026 | Claude (Anthropic), Claude Code | ISEF AI compliance review. See below. | This log and the code headers |
| Dec 14, 2026 | Claude (Anthropic), Claude Code | Review of what my project is missing, and putting `Rational.md` in assignment order. See below. | Advice only, and the order of `Rational.md` |

## Claude compliance review: December 8, 2026

I used Claude (Anthropic, 2026) to get my project's AI compliance as good as possible. Claude read my GitHub repository and the ISEF AI guidance, told me where the project did and did not meet it, and checked my writing and citations. Claude made these changes, and I approved each one:

- Removed the AI-generated images from the project.
- Created this log, wrote its layout, and filled it in from the code headers and my instructions.
- Formatted the saved AI response so it can be shown in a labeled box.

Claude did not write any of my research, rationale, procedure, or project code.

Prompts I gave Claude:

1. "Look through Dirtlets github. Does this violate ISEFs AI useage Policy"
2. Remove the AI images, keep my new AI disclaimer, and add an AI use log for me to set up.
3. "How do I make little subboxes to put text in in md files"
4. Shared my rationale and procedure assignments and my logbook to explain why the writing style changes.
5. "Check again where I stand for AI guidelines"
6. Fix the `Object-Detection-test.py` header, add headers to the other files, fill in this log with the files ranked by AI use, and record that I used Claude for compliance.

## Claude project review: December 14, 2026

I asked Claude (Anthropic, 2026) what is lacking in my project that could be better. Claude read my GitHub repository, including my imported assignments and my simulation plan, and listed the gaps below. These are suggestions only. I decide what to change and do the work myself.

Claude also put the sections of `Rational.md` in assignment order (#2, #3, #4, #5, #6, #7, Data Analysis Plan, Research/Engineering Proposal). Claude only moved whole sections. It did not change, add, or remove any of my writing.

Prompts I gave Claude:

1. "What is lacking in my project that could be better?"
2. "Add this into the AI use disclaimer md file but reorganize the rational without changing any writing just put the stuff into order."

<details>
<summary>Claude's review (AI-generated, Claude, Anthropic, 2026)</summary>

> **AI response: Claude (Anthropic, 2026)**
>
> The biggest gap is test data. Nothing has been measured yet, and engineering projects are judged mostly on testing the design against its criteria.
>
> 1. **No test results yet.** The Data Analysis Plan lists good measures (runtime, speed, % of area mapped, interventions, recovery success), but there are no data tables or results. Start one real test log now, even with one rover. Each run gets the date, the conditions, and the numbers.
> 2. **The claim is bigger than the hardware.** The goal is a mixed swarm that beats a single rover, but there is one rover. Make the simulation the core: measure the real rover's speed, battery life, and lidar range, put those numbers into the simulation, and compare 1 vs. 2 vs. 4 rovers on % mapped over time and on what happens when a rover fails.
> 3. **The design criteria have no target numbers.** Set pass/fail targets before testing, for example cost per rover, % of a test area mapped in a set time, rescues per 15 minutes of driving, and time to choose a new leader after the old one fails. The hypothesis field in #5 is empty.
> 4. **The Health Score code is a placeholder.** Network status is random, variables are not defined, and the scoring functions do not return anything. Finish it in the simulation and test it by making things fail on purpose: kill the leader, drain a battery, drop the signal.
> 5. **No comparison baseline.** Compare frontier exploration against random driving, 1 rover against many, or a map driven by hand as the "true" map.
> 6. **The paperwork is hard to follow.** `Rational.md` holds every assignment with the rubric text and is about 3,500 lines long. Give the repo a short Research Plan page with the question, design criteria, procedure, data, and results. Keep dated logbook entries going, since the Google logbook stops at Oct 5.
> 7. **AI compliance.** `Simulation/sim.py` needs an AI header before it is committed, and `RC Website/index.html` needs a row in this log.
>
> Smaller gaps: the procedure has no disposal and clean-up steps (LiPo disposal, failed prints), and the statistics plan should pick a number of trials and say which average and spread will be reported.
>
> If only two things get done before February: connect the simulation to measurements from the real rover, and collect data against target numbers.

</details>

## Prompt log

ISEF asks for a log of the prompts used for AI-written code and for idea development. Add each prompt with its date below.

| Date | Tool | Prompt | What I used from the answer |
|---|---|---|---|
| | | | |
