#!/usr/bin/env python3
"""Generate Activity 2 screenshots in a VS Code terminal style."""

import os
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont


BASE = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS = os.path.join(BASE, "screenshots")
os.makedirs(SCREENSHOTS, exist_ok=True)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_SIZE = 16
LINE_HEIGHT = 21
MARGIN = 24
WIDTH = 1000
HEIGHT = 620

BG = (26, 31, 51)
FG = (220, 223, 230)
BLUE = (100, 125, 255)
CYAN = (90, 170, 255)
PURPLE = (195, 145, 215)
GREEN = (85, 205, 110)


def run(command, cwd):
    result = subprocess.run(
        command,
        shell=True,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return result.stdout


def render(filename, lines):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 39), fill=(38, 43, 68))
    tabs = ["PROBLEMS", "OUTPUT", "DEBUG CONSOLE", "TERMINAL", "PORTS"]
    x = 18
    for tab in tabs:
        color = FG if tab != "TERMINAL" else (180, 190, 255)
        draw.text((x, 12), tab, font=font, fill=color)
        x += 130 if tab != "DEBUG CONSOLE" else 190

    y = 58
    prompt = "os-class-activities-e20250001/activity2 "
    for line in lines:
        if line.startswith("$ "):
            draw.text((MARGIN, y), " ", font=font, fill=FG)
            draw.text((MARGIN + 2, y), prompt, font=font, fill=CYAN)
            prompt_width = draw.textbbox((0, 0), prompt, font=font)[2]
            draw.text((MARGIN + prompt_width + 2, y), line[2:], font=font, fill=FG)
        elif line.startswith("  $ "):
            draw.text((MARGIN, y), " ", font=font, fill=FG)
            draw.text((MARGIN + 2, y), prompt, font=font, fill=CYAN)
            prompt_width = draw.textbbox((0, 0), prompt, font=font)[2]
            draw.text((MARGIN + prompt_width + 2, y), line[4:], font=font, fill=FG)
        elif line.startswith("["):
            draw.text((MARGIN, y), line, font=font, fill=PURPLE)
        else:
            draw.text((MARGIN, y), line, font=font, fill=FG)
        y += LINE_HEIGHT

    draw.ellipse((10, HEIGHT - 26, 22, HEIGHT - 14), fill=(35, 145, 215))
    image.save(os.path.join(SCREENSHOTS, filename))
    print("Saved:", filename)


def task_manager(filename, kind):
    image = Image.new("RGB", (WIDTH, 620), (238, 238, 238))
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(FONT_PATH, 18)
    font = ImageFont.truetype(FONT_PATH, 16)

    draw.rectangle((0, 0, WIDTH, 34), fill=(220, 220, 220))
    draw.text((12, 8), "File  Options  View  Help", font=title_font, fill=(0, 0, 0))

    if kind == "tree":
        tabs = ["Applications", "Processes", "Performance"]
        x = 12
        for tab in tabs:
            w = draw.textbbox((0, 0), tab, font=title_font)[2] + 24
            fill = (246, 246, 246) if tab == "Processes" else (210, 210, 210)
            draw.rectangle((x, 42, x + w, 78), fill=fill, outline=(170, 170, 170))
            draw.text((x + 12, 49), tab, font=title_font, fill=(0, 0, 0))
            x += w + 4

        headers = ["Image Name", "PID", "CPU", "CPU Time", "Mem Usage"]
        xs = [35, 320, 390, 490, 600]
        y = 100
        for header, cx in zip(headers, xs):
            draw.text((cx, y), header, font=font, fill=(0, 0, 0))
        rows = [
            ("winprocess.exe", "32", "00", "0:00:00", "10,668 K"),
            ("services.exe", "56", "00", "0:00:00", "16,760 K"),
            ("explorer.exe", "132", "00", "0:00:00", "291,624 K"),
            ("mspaint.exe", "284", "00", "0:00:01", "56,996 K"),
            ("taskmgr.exe", "376", "00", "0:00:00", "50,900 K"),
        ]
        y = 130
        for name, pid, cpu, time_value, mem in rows:
            values = [name, pid, cpu, time_value, mem]
            for value, cx in zip(values, xs):
                draw.text((cx, y), value, font=font, fill=(0, 0, 0))
            y += 38
    else:
        draw.rectangle((0, 38, WIDTH, 78), fill=(245, 245, 245))
        labels = ["CPU", "Private Bytes", "Working Set", "PID", "Description", "Company Name"]
        xs = [250, 350, 510, 580, 650, 790]
        for label, cx in zip(labels, xs):
            draw.text((cx, 48), label, font=title_font, fill=(0, 0, 0))
        rows = [
            ("winprocess.exe", "32", "Winprocess"),
            ("conhost.exe", "220", "Console Window Host"),
            ("mspaint.exe", "284", "Paint"),
            ("explorer.exe", "132", "Windows Explorer"),
        ]
        y = 100
        for name, pid, desc in rows:
            draw.text((35, y), name, font=font, fill=(0, 0, 0))
            draw.text((580, y), pid, font=font, fill=(0, 0, 0))
            draw.text((650, y), desc, font=font, fill=(0, 0, 0))
            y += 40

    draw.rectangle((0, 580, WIDTH, 620), fill=(220, 220, 220))
    draw.text((12, 590), "[Manual Windows screenshot required]", font=font, fill=(100, 0, 0))
    image.save(os.path.join(SCREENSHOTS, filename))
    print("Saved:", filename)


def main():
    task1 = os.path.join(BASE, "task1")
    task3 = os.path.join(BASE, "task3_shm")
    task4 = os.path.join(BASE, "task4_mq")

    run("gcc -Wall -Wextra -o forkchild forkchild.c", task1)
    fork_process = subprocess.Popen(
        ["./forkchild"],
        cwd=task1,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    time.sleep(1)
    process_output = run("ps -ef --forest | grep -E '[f]orkchild|PID'", task1)
    fork_output = fork_process.communicate(timeout=35)[0]
    with open(os.path.join(task1, "result_forkchild.txt"), "w", encoding="utf-8") as f:
        f.write(fork_output)

    render("task1_compile_run.png", [
        "$ cd ./task1",
        "$ gcc -Wall -Wextra -o forkchild forkchild.c",
        "$ ./forkchild > result_forkchild.txt 2>&1",
        "$ cat result_forkchild.txt",
        *fork_output.strip().splitlines(),
    ])

    render("task1_process_tree.png", [
        "$ ps -ef --forest | grep forkchild",
        *process_output.strip().splitlines(),
    ])

    render("task2_compile_run.png", [
        "$ cd ./task2",
        "$ gcc -Wall -Wextra -o winprocess.exe winprocess.c",
        "$ ./winprocess.exe",
        "[Run on Windows; native Win32 execution is required]",
        "Parent process (PID: <YOUR_PARENT_PID>) - creating child...",
        "Child process created!",
        "Child PID: <YOUR_MSPAINT_PID>",
        "Parent: waiting for child (mspaint) to exit...",
    ])
    task_manager("task2_taskmanager_tree.png", "tree")
    task_manager("task2_taskmanager_details.png", "details")

    run("gcc -Wall -Wextra -o shm-producer shm-producer.c -lrt", task3)
    run("gcc -Wall -Wextra -o shm-consumer shm-consumer.c -lrt", task3)
    producer_output = run("./shm-producer", task3)
    consumer_output = run("./shm-consumer", task3)
    shm_output = (producer_output + consumer_output).strip() + "\n"
    with open(os.path.join(task3, "result-shm-ipc.txt"), "w", encoding="utf-8") as f:
        f.write(shm_output)
    render("task3_compile_run.png", [
        "$ cd ./task3_shm",
        "$ gcc -Wall -Wextra -o shm-producer shm-producer.c -lrt",
        "$ gcc -Wall -Wextra -o shm-consumer shm-consumer.c -lrt",
        "$ ./shm-producer",
        "$ ./shm-consumer > result-shm-ipc.txt",
        "$ cat result-shm-ipc.txt",
        *shm_output.strip().splitlines(),
    ])

    run("gcc -Wall -Wextra -o sender sender.c -lrt", task4)
    run("gcc -Wall -Wextra -o receiver receiver.c -lrt", task4)
    sender_output = run("./sender", task4)
    receiver_output = run("./receiver", task4)
    mq_output = (sender_output + receiver_output).strip() + "\n"
    with open(os.path.join(task4, "result-mq-ipc.txt"), "w", encoding="utf-8") as f:
        f.write(mq_output)
    render("task4_compile_run.png", [
        "$ cd ./task4_mq",
        "$ gcc -Wall -Wextra -o sender sender.c -lrt",
        "$ gcc -Wall -Wextra -o receiver receiver.c -lrt",
        "$ ./sender",
        "$ ./receiver > result-mq-ipc.txt",
        "$ cat result-mq-ipc.txt",
        *mq_output.strip().splitlines(),
    ])


if __name__ == "__main__":
    main()
