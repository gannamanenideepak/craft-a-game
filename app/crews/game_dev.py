"""Game Development Crew: Designer -> Python/Pygame Developer -> QA Reviewer."""

from crewai import Agent, Crew, LLM, Process, Task


CREW_META = {
    "id": "game_dev",
    "name": "Game Development Crew",
    "tagline": "Idea to playable Pygame script in 3 stages",
    "description": (
        "Turns a rough game concept into a structured Game Design Document, "
        "a complete single-file Pygame implementation, and a QA-reviewed final build."
    ),
    "icon": "gamepad",
    "input_key": "game_idea",
    "input_label": "Game Idea",
    "input_placeholder": "Describe a 2D game idea (e.g., an endless runner, space shooter, maze escape)...",
    "sample_input": "A fun endless runner where a character jumps over obstacles",
    "presets": [
        {
            "id": "brick_breaker",
            "title": "Brick Breaker",
            "mode": "Solo",
            "summary": "Bounce a ball off a paddle to smash tiles and catch power-ups.",
            "prompt": (
                "Build a Brick Breaker arcade game with a controllable bottom paddle (Left/Right arrows or mouse), "
                "a bouncing ball, and rows of colorful breakable tiles. When tiles break, occasionally drop power-ups "
                "such as multi-ball (2 balls) or wider paddle. Ensure clean ball-paddle bounce physics (snap ball above "
                "paddle on collision and force upward velocity so it never sticks). Track score and lives, and if the "
                "ball misses the paddle show Game Over with a click/Space to restart."
            ),
        },
        {
            "id": "flappy_bird",
            "title": "Flappy Bird",
            "mode": "Solo",
            "summary": "Tap Space or click to fly through endless pipe gaps.",
            "prompt": (
                "Build a Flappy Bird style 2D endless flyer where gravity pulls the bird down and pressing Space or "
                "clicking makes it flap upward. Spawn scrolling top and bottom pipes with random gap heights, "
                "increment score when passing each pipe, and on collision show Game Over with Space/click to restart."
            ),
        },
        {
            "id": "tic_tac_toe",
            "title": "Tic-Tac-Toe",
            "mode": "vs AI",
            "summary": "Classic 3x3 strategy duel against a smart computer opponent.",
            "prompt": (
                "Build an interactive 3x3 Tic-Tac-Toe game where the human player is X (click any empty cell) and "
                "a smart AI bot plays O (wins if possible, blocks player wins, otherwise picks strategic squares). "
                "Highlight winning lines, display Win/Lose/Draw status and score tally, and include a Restart button."
            ),
        },
        {
            "id": "connect_4",
            "title": "Connect 4",
            "mode": "vs AI",
            "summary": "Drop discs into a 7x6 grid to beat the AI four-in-a-row.",
            "prompt": (
                "Build a Connect 4 game with a 7-column by 6-row grid. The human player clicks a column to drop a red disc, "
                "and a smart AI bot responds with yellow discs (taking winning moves or blocking 3-in-a-row). "
                "Highlight the winning 4 discs, show turn/result status, and include a Restart button."
            ),
        },
        {
            "id": "air_hockey",
            "title": "Air Hockey",
            "mode": "vs AI",
            "summary": "Fast-paced rink duel against an AI striker to score goals.",
            "prompt": (
                "Build a top-down 2D Air Hockey game with a rink, center line, and top/bottom goals. "
                "The human player controls the bottom striker with the mouse (clamped to the bottom half), "
                "and an AI opponent controls the top striker to defend and hit the puck back. "
                "Ensure clean puck-striker and wall bounce physics without sticking, track score to 7 points, "
                "and include a Restart button on Game Over."
            ),
        },
        {
            "id": "sudoku",
            "title": "Sudoku",
            "mode": "Solo",
            "summary": "Classic 9x9 number puzzle with conflict hints and validation.",
            "prompt": (
                "Build an interactive 9x9 Sudoku puzzle game with a valid generated or pre-built solvable puzzle. "
                "Players click any empty cell and press keys 1-9 to fill numbers (or Backspace/0 to clear), "
                "with locked clue cells styled differently, conflict highlighting for invalid numbers, "
                "a Reset/New Puzzle button, and a Victory screen when the board is solved."
            ),
        },
        {
            "id": "snake_apple",
            "title": "Snake & Apple",
            "mode": "Solo",
            "summary": "Eat apples to grow longer without hitting walls or yourself.",
            "prompt": (
                "Build a classic grid-based Snake & Apple game. Control the snake with Arrow keys or WASD "
                "(preventing instant 180-degree self-reversal), spawn red apples on empty grid cells, "
                "grow the snake and increment score when eating an apple, and show Game Over on wall or "
                "self-collision with Space/click to restart."
            ),
        },
    ],
    "output_filename": "game.py",
    "agents": [
        {
            "role": "Creative Game Designer",
            "goal": "Come up with fun, feasible game concepts and detailed mechanics based on user idea",
        },
        {
            "role": "Senior Python Game Developer",
            "goal": "Write clean, working Python code (using Pygame) for the described game",
        },
        {
            "role": "QA Engineer & Code Reviewer",
            "goal": "Test, review, and improve the code for bugs, playability, and completeness",
        },
    ],
    "tasks": ["Game Design Document", "Pygame Implementation", "QA Review & Final Code"],
}


def build_crew(llm: LLM, task_callback=None) -> Crew:
    """Assemble the 3-agent sequential Game Development Crew."""
    game_designer = Agent(
        role="Creative Game Designer",
        goal="Come up with fun, feasible game concepts and detailed mechanics based on user idea",
        backstory=(
            "You are an experienced game designer.\n"
            "You excel at turning vague ideas into clear, exciting game designs including:\n"
            "- core loop, rules, win/lose conditions\n"
            "- basic entities (player, enemies, items)\n"
            "- controls and feel\n"
            "Keep it simple enough to implement in pure Python + Pygame in one file."
        ),
        verbose=True,
        llm=llm,
    )

    senior_engineer = Agent(
        role="Senior Python Game Developer",
        goal="Write clean, working Python code (using Pygame) for the described game",
        backstory=(
            "You are a senior software engineer specialized in Python game development with Pygame.\n"
            "You write structured, readable code with:\n"
            "- Proper game loop, event handling, drawing\n"
            "- Comments explaining key parts\n"
            "- Error handling where needed\n"
            "You always produce a complete, runnable .py file."
        ),
        verbose=True,
        llm=llm,
    )

    qa_engineer = Agent(
        role="QA Engineer & Code Reviewer",
        goal="Test, review, and improve the code for bugs, playability, and completeness",
        backstory=(
            "You are a meticulous QA engineer and code reviewer.\n"
            "You carefully check:\n"
            "- Does the code run without errors?\n"
            "- Does it implement ALL the designed features?\n"
            "- Is it fun/playable? Any obvious balance issues?\n"
            "- Code style, variable names, comments\n"
            "Suggest fixes or small improvements and output the FINAL improved code."
        ),
        verbose=True,
        llm=llm,
    )

    task_design = Task(
        description=(
            "Take the user's game idea: {game_idea}\n"
            "1. Clarify and expand it into a fun, simple 2D game\n"
            "2. Describe: objective, controls, entities, win/lose\n"
            "3. Keep scope small (one level, basic mechanics)\n"
            "Output format:\n"
            "## Game Design Document\n"
            "- Title: ...\n"
            "- Genre: ...\n"
            "- Objective: ...\n"
            "- Controls: ...\n"
            "- Entities: ...\n"
            "- Mechanics: ..."
        ),
        expected_output="A clear markdown Game Design Document",
        agent=game_designer,
    )

    task_code = Task(
        description=(
            "Using the game design from the previous task,\n"
            "Write a COMPLETE, standalone Python script using Pygame that is compatible with BOTH desktop Python and pygbag (WebAssembly).\n"
            "- Include import asyncio, pygame, sys, random (if needed)\n"
            "- Wrap the main game loop inside `async def main():` and call `asyncio.run(main())` at the bottom\n"
            "- Call `await asyncio.sleep(0)` at the end of every frame inside the game loop (right after pygame.display.flip() / clock.tick())\n"
            "- Use `pygame.font.Font(None, size)` instead of SysFont so fonts work in WebAssembly\n"
            "- For any ball/paddle/wall collisions, prevent sticking: only bounce when moving toward the surface, snap the ball outside the colliding rect (e.g., `ball_rect.bottom = paddle_rect.top`), and set `vy = -abs(vy)`\n"
            "- Do NOT call `pygame.quit()` or `sys.exit()` unless the user closes the window; keep the loop running cleanly\n"
            "- Add simple comments\n"
            "- Final answer MUST be ONLY the Python code in a ```python code block and Instructions on how to play the game"
        ),
        expected_output="A complete pygbag-compatible runnable Pygame Python script",
        agent=senior_engineer,
        context=[task_design],
    )

    task_review = Task(
        description=(
            "Review the Python code from the previous task.\n"
            "1. Check for syntax/runtime errors\n"
            "2. Verify it matches the design document\n"
            "3. Verify pygbag WebAssembly compatibility: `import asyncio`, `async def main():`, `await asyncio.sleep(0)` inside the game loop, `asyncio.run(main())` at the end, and `pygame.font.Font(None, ...)`\n"
            "4. Check collision physics: ensure balls/entities cannot get stuck inside paddles or walls (must snap position outside collider and enforce directional velocity like `vy = -abs(vy)`)\n"
            "5. Suggest fixes/improvements if needed\n"
            "6. Output the FINAL, improved, ready-to-run code\n"
            "Your final answer MUST be ONLY the complete Python code in a ```python code block along with the instructions on how to play the game"
        ),
        expected_output="Final polished, pygbag-compatible Pygame Python script and instructions on how to play the game",
        agent=qa_engineer,
        context=[task_design, task_code],
    )

    return Crew(
        agents=[game_designer, senior_engineer, qa_engineer],
        tasks=[task_design, task_code, task_review],
        process=Process.sequential,
        verbose=True,
        task_callback=task_callback,
    )


def run_single_stage(stage_idx: int, llm: LLM, game_idea: str, prior_outputs: list[str]) -> str:
    """Execute a single stage (0=Designer, 1=Developer, 2=QA) with prior stage outputs."""
    if stage_idx == 0:
        agent = Agent(
            role="Creative Game Designer",
            goal="Come up with fun, feasible game concepts and detailed mechanics based on user idea",
            backstory=(
                "You are an experienced game designer.\n"
                "You excel at turning vague ideas into clear, exciting game designs including:\n"
                "- core loop, rules, win/lose conditions\n"
                "- basic entities (player, enemies, items)\n"
                "- controls and feel\n"
                "Keep it simple enough to implement in pure Python + Pygame in one file."
            ),
            verbose=True,
            llm=llm,
        )
        task = Task(
            description=(
                f"Take the user's game idea: {game_idea}\n"
                "1. Clarify and expand it into a fun, simple 2D game\n"
                "2. Describe: objective, controls, entities, win/lose\n"
                "3. Keep scope small (one level, basic mechanics)\n"
                "Output format:\n"
                "## Game Design Document\n"
                "- Title: ...\n"
                "- Genre: ...\n"
                "- Objective: ...\n"
                "- Controls: ...\n"
                "- Entities: ...\n"
                "- Mechanics: ..."
            ),
            expected_output="A clear markdown Game Design Document",
            agent=agent,
        )
    elif stage_idx == 1:
        design_doc = prior_outputs[0] if prior_outputs else game_idea
        agent = Agent(
            role="Senior Python Game Developer",
            goal="Write clean, working Python code (using Pygame) for the described game",
            backstory=(
                "You are a senior software engineer specialized in Python game development with Pygame.\n"
                "You write structured, readable code with:\n"
                "- Proper game loop, event handling, drawing\n"
                "- Comments explaining key parts\n"
                "- Error handling where needed\n"
                "You always produce a complete, runnable .py file."
            ),
            verbose=True,
            llm=llm,
        )
        task = Task(
            description=(
                f"Using this Game Design Document:\n\n{design_doc}\n\n"
                "Write a COMPLETE, standalone Python script using Pygame that is compatible with BOTH desktop Python and pygbag (WebAssembly).\n"
                "- Include import asyncio, pygame, sys, random (if needed)\n"
                "- Wrap the main game loop inside `async def main():` and call `asyncio.run(main())` at the bottom\n"
                "- Call `await asyncio.sleep(0)` at the end of every frame inside the game loop (right after pygame.display.flip() / clock.tick())\n"
                "- Use `pygame.font.Font(None, size)` instead of SysFont so fonts work in WebAssembly\n"
                "- For any ball/paddle/wall collisions, prevent sticking: only bounce when moving toward the surface, snap the ball outside the colliding rect (e.g., `ball_rect.bottom = paddle_rect.top`), and set `vy = -abs(vy)`\n"
                "- Do NOT call `pygame.quit()` or `sys.exit()` unless the user closes the window; keep the loop running cleanly\n"
                "- Add simple comments\n"
                "- Final answer MUST be ONLY the Python code in a ```python code block and Instructions on how to play the game"
            ),
            expected_output="A complete pygbag-compatible runnable Pygame Python script",
            agent=agent,
        )
    else:
        design_doc = prior_outputs[0] if len(prior_outputs) > 0 else game_idea
        draft_code = prior_outputs[1] if len(prior_outputs) > 1 else ""
        agent = Agent(
            role="QA Engineer & Code Reviewer",
            goal="Test, review, and improve the code for bugs, playability, and completeness",
            backstory=(
                "You are a meticulous QA engineer and code reviewer.\n"
                "You carefully check:\n"
                "- Does the code run without errors?\n"
                "- Does it implement ALL the designed features?\n"
                "- Is it fun/playable? Any obvious balance issues?\n"
                "- Code style, variable names, comments\n"
                "Suggest fixes or small improvements and output the FINAL improved code."
            ),
            verbose=True,
            llm=llm,
        )
        task = Task(
            description=(
                f"Game Design Document:\n{design_doc}\n\n"
                f"Draft Python Code:\n{draft_code}\n\n"
                "Review the Python code above:\n"
                "1. Check for syntax/runtime errors\n"
                "2. Verify it matches the design document\n"
                "3. Verify pygbag WebAssembly compatibility: `import asyncio`, `async def main():`, `await asyncio.sleep(0)` inside the game loop, `asyncio.run(main())` at the end, and `pygame.font.Font(None, ...)`\n"
                "4. Check collision physics: ensure balls/entities cannot get stuck inside paddles or walls (must snap position outside collider and enforce directional velocity like `vy = -abs(vy)`)\n"
                "5. Output the FINAL, improved, ready-to-run code\n"
                "Your final answer MUST be ONLY the complete Python code in a ```python code block along with the instructions on how to play the game"
            ),
            expected_output="Final polished, pygbag-compatible Pygame Python script and instructions on how to play the game",
            agent=agent,
        )

    mini_crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True,
    )
    result = mini_crew.kickoff()
    return getattr(result, "raw", str(result))
