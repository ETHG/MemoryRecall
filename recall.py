import pygame
import random
import time
import sys

pygame.init()

# Screen setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Free Recall Experiment")

FONT = pygame.font.SysFont("arial", 28)
SMALL_FONT = pygame.font.SysFont("arial", 22)
CLOCK = pygame.time.Clock()

# Word lists (15 words each) - you can customize these
word_lists = [
    ["apple", "table", "river", "cloud", "mountain", "window", "garden", "pencil", "flower", "chair", "book", "phone", "light", "door", "car"],
    ["dog", "cat", "bird", "fish", "horse", "cow", "sheep", "lion", "tiger", "bear", "wolf", "fox", "rabbit", "deer", "monkey"],
    ["red", "blue", "green", "yellow", "purple", "orange", "black", "white", "pink", "brown", "gray", "gold", "silver", "bronze", "cyan"],
    ["run", "jump", "swim", "fly", "dance", "sing", "write", "read", "cook", "drive", "walk", "climb", "throw", "catch", "laugh"],
    ["happy", "sad", "angry", "calm", "bright", "dark", "loud", "quiet", "fast", "slow", "hot", "cold", "soft", "hard", "sweet"]
]

# Tasks
TASKS = ["Baseline", "Presentation Rate", "Working Memory", "Pause"]
REPEATS = 5

# Timing constants (in seconds)
INTRO_TIME = 20
INSTRUCTION_TIME = 6
PAUSE_INSTRUCTION_TIME = 4
WORD_TIME_BASELINE = 1.5
WORD_TIME_FAST = 0.75
PAUSE_AFTER_LIST = 10
RECALL_TIME = 60
BREAK_TIME_MIN = 60  # 1 minute minimum break
BREAK_TIME_MAX = 120 # 2 minutes max break

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

def draw_text_center(text, font, y_offset=0):
    screen.fill(WHITE)
    lines = text.split('\n')
    total_height = len(lines) * font.get_height()
    start_y = (HEIGHT - total_height) // 2 + y_offset
    for i, line in enumerate(lines):
        rendered = font.render(line, True, BLACK)
        rect = rendered.get_rect(center=(WIDTH // 2, start_y + i * font.get_height()))
        screen.blit(rendered, rect)
    pygame.display.flip()

def wait_for_key():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return

def show_intro():
    intro_text = ("Thank you for participating.\n\n"
                  "In this experiment, you will hear a list of words presented one by one.\n"
                  "Your task is to remember as many words as possible.\n"
                  "After the list ends, you will be asked to write down all the words you can recall, in any order.")
    draw_text_center(intro_text, FONT)
    start_time = time.time()
    while time.time() - start_time < INTRO_TIME:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return
        CLOCK.tick(30)

def show_instruction(text, duration):
    draw_text_center(text, FONT)
    start_time = time.time()
    while time.time() - start_time < duration:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return
        CLOCK.tick(30)

def present_words(words, word_time):
    screen.fill(WHITE)
    pygame.display.flip()
    for word in words:
        screen.fill(WHITE)
        rendered = FONT.render(word, True, BLACK)
        rect = rendered.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(rendered, rect)
        pygame.display.flip()
        start = time.time()
        while time.time() - start < word_time:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            CLOCK.tick(30)

def pause_blank(duration):
    screen.fill(WHITE)
    pygame.display.flip()
    start = time.time()
    while time.time() - start < duration:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        CLOCK.tick(30)

def get_recall_response():
    input_text = ""
    start_time = time.time()
    while True:
        elapsed = time.time() - start_time
        if elapsed > RECALL_TIME:
            break
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return input_text.strip()
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    if len(event.unicode) == 1 and event.unicode.isprintable():
                        input_text += event.unicode
        # Draw input box
        screen.fill(WHITE)
        prompt = "Now, please write down all the words you remember in any order. You have 60 seconds.\n(Press Enter to submit early)"
        lines = prompt.split('\n')
        y = HEIGHT // 6
        for line in lines:
            rendered = FONT.render(line, True, BLACK)
            rect = rendered.get_rect(center=(WIDTH // 2, y))
            screen.blit(rendered, rect)
            y += FONT.get_height() + 5

        # Draw typed text (wrap if needed)
        wrapped_text = wrap_text(input_text, FONT, WIDTH - 40)
        y = HEIGHT // 3
        for line in wrapped_text:
            rendered = FONT.render(line, True, BLACK)
            screen.blit(rendered, (20, y))
            y += FONT.get_height() + 5

        # Draw timer
        timer_text = f"Time left: {int(RECALL_TIME - elapsed)} seconds"
        timer_render = SMALL_FONT.render(timer_text, True, BLACK)
        screen.blit(timer_render, (WIDTH - 220, HEIGHT - 40))

        pygame.display.flip()
        CLOCK.tick(30)
    return input_text.strip()

def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = ""
    for word in words:
        test_line = current_line + word + " "
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + " "
    lines.append(current_line)
    return lines

def break_time():
    break_text = "Take a short break. Press any key to continue when ready."
    draw_text_center(break_text, FONT)
    wait_for_key()

def run_trial(task_name, word_list):
    if task_name == "Baseline":
        show_instruction("Listen carefully to the words.\nThey will be presented at a rate of one word every 1.5 seconds.", INSTRUCTION_TIME)
        present_words(word_list, WORD_TIME_BASELINE)
        recall = get_recall_response()
        return recall

    elif task_name == "Presentation Rate":
        show_instruction("Now, the words will be presented faster, one every 0.75 seconds.\nTry to remember as many as you can.", INSTRUCTION_TIME)
        present_words(word_list, WORD_TIME_FAST)
        recall = get_recall_response()
        return recall

    elif task_name == "Working Memory":
        show_instruction("This time, after the list is presented, you will do a short task before recalling the words.", INSTRUCTION_TIME)
        present_words(word_list, WORD_TIME_FAST)
        # The original instructions mention a working memory task (counting backward by 3s for 15s),
        # but your script doesn't specify how to implement it interactively.
        # For simplicity, we just wait 15 seconds here.
        show_instruction("Please count backward aloud from 100 by 3s for 15 seconds.", 15)
        recall = get_recall_response()
        return recall

    elif task_name == "Pause":
        show_instruction("This time, after the list ends, there will be a 10 second pause before you recall the words.", PAUSE_INSTRUCTION_TIME)
        show_instruction("Listen carefully to the words.\nThey will be presented at a rate of one word every 1.5 seconds.", INSTRUCTION_TIME)
        present_words(word_list, WORD_TIME_BASELINE)
        pause_blank(PAUSE_AFTER_LIST)
        recall = get_recall_response()
        return recall

def main():
    show_intro()

    # Prepare trials: 5 repeats, each starting with Baseline, then randomized other tasks
    all_trials = []
    for _ in range(REPEATS):
        other_tasks = TASKS.copy()
        other_tasks.remove("Baseline")
        random.shuffle(other_tasks)
        trial_order = ["Baseline"] + other_tasks
        all_trials.extend(trial_order)

    # Use word lists cycling through
    word_list_index = 0

    results = []

    for i, task in enumerate(all_trials):
        break_time()
        trial_text = f"Trial {i+1} of {len(all_trials)}\nTask: {task}"
        draw_text_center(trial_text, FONT)
        wait_for_key()

        # Select word list
        word_list = word_lists[word_list_index % len(word_lists)]
        word_list_index += 1

        recall_response = run_trial(task, word_list)
        results.append({
            "trial": i+1,
            "task": task,
            "word_list": word_list,
            "recall": recall_response
        })

        # After each trial, remind human to confirm results during break
        draw_text_center("Please confirm the results during the break.\nPress any key to continue.", FONT)
        wait_for_key()

    # End of experiment
    draw_text_center("Experiment complete.\nThank you for participating!", FONT)
    pygame.time.wait(5000)

    # Save results to a file
    with open("free_recall_results.txt", "w") as f:
        for r in results:
            f.write(f"Trial {r['trial']} - Task: {r['task']}\n")
            f.write(f"Word List: {', '.join(r['word_list'])}\n")
            f.write(f"Recall Response: {r['recall']}\n\n")

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()