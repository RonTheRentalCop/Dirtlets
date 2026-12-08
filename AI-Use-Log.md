# AI Use Log

This log records every use of AI in the Dirtlets project, following the Regeneron ISEF guidance "Use of generative AI to support a research project" (Society for Science, Oct 2025). My research plan, rationale, abstract, and papers were written by me without AI.

## Code written with AI help, ranked from most to least AI

Score: 5 = mostly written by AI, 1 = AI only fixed small mistakes, 0 = no AI.

| Rank | File | AI score | What AI did | Status |
|---|---|---|---|---|
| 1 | `Core/depth-nav/depth_nav.py` | 5 | AI heavily assisted the scripting and logic. Some of the logic and design is mine. | Scrapped. The depth model idea is no longer part of the project. |
| 2 | `Core/joystick_server.py` | 4 | Claude generated the GUI and server code. I designed the movement logic based on joystick input. | In use |
| 3 | `Core/autonomous_navigation.py` | 4 | Code generation by Claude. | In use |
| 4 | `startup.py` | 4 | The menu, key handling, and video renderer were rewritten with Claude. The video-to-ASCII idea is based on https://github.com/davidumoru/ascii-render | In use |
| 5 | `Core/Lidar_3d_map_test.py` | 3 | The initial logic and parts are mine. Claude generated the revisions. | In use |
| 6 | `Core/depth-nav/trainer_gui.py` | 2 | Small scripting mistakes and troubleshooting. | Scrapped with the depth model |
| 7 | `RC Website/driver_server.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 8 | `RC Website/main.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 9 | `RC Website/robot_server.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 10 | `firmware/micropython/motor_controller/motor.py` | 2 | Small scripting mistakes and troubleshooting while fixing shorted electronics. | In use |
| 11 | `firmware/micropython/motor_controller/lidar.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 12 | `firmware/micropython/motor_controller/wifi.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 13 | `firmware/micropython/motor_controller/config.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 14 | `firmware/micropython/send_command.py` | 2 | Small scripting mistakes and troubleshooting. | In use |
| 15 | `Core/Object-Detection-test.py` | 0 | No AI yet. All current code is mine. The disclaimer is kept because I will most likely use AI on it later. | In use |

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

## Claude compliance review: December 8, 2026

I used Claude (Anthropic, 2026) to get my project's AI compliance as good as possible. Claude read my GitHub repository and the ISEF AI guidance, told me where the project did and did not meet it, and checked my writing and citations. Claude made these changes, and I approved each one:

- Removed the AI-generated images from the project.
- Created this log, wrote its layout, and filled it in from the code headers and my instructions.
- Wrote the wording of the "No AI was used" headers and the `Object-Detection-test.py` header.
- Formatted the saved AI response so it can be shown in a labeled box.

Claude did not write any of my research, rationale, procedure, or project code.

Prompts I gave Claude:

1. "Look through Dirtlets github. Does this violate ISEFs AI useage Policy"
2. Remove the AI images, keep my new AI disclaimer, and add an AI use log for me to set up.
3. "How do I make little subboxes to put text in in md files"
4. Put a saved AI response in a box.
5. "Go through the project compare text to AI detectors ect I did not use AI for the research materials but I want to know anyway"
6. Shared my rationale and procedure assignments and my logbook to explain why the writing style changes.
7. "Check again where I stand for AI guidelines"
8. Fix the `Object-Detection-test.py` header, add headers to the other files, fill in this log with the files ranked by AI use, and record that I used Claude for compliance.

## Prompt log

ISEF asks for a log of the prompts used for AI-written code and for idea development. Add each prompt with its date below.

| Date | Tool | Prompt | What I used from the answer |
|---|---|---|---|
| | | | |
