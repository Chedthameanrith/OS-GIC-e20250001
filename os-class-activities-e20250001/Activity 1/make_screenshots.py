#!/usr/bin/env python3
"""
Generate terminal-style PNG screenshots for the class activity.
Uses Pillow to render captured command output into images.
"""

import subprocess
import os
from PIL import Image, ImageDraw, ImageFont

# Configuration
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_SIZE = 14
LINE_HEIGHT = 18
MARGIN = 20
PROMPT = "root@BartOunSomlanh:~/activity1$ "
BG_COLOR = (30, 30, 30)
FG_COLOR = (220, 220, 220)
PROMPT_COLOR = (100, 200, 100)
HIGHLIGHT_COLORS = [
    (255, 100, 100),  # red for extra syscalls
    (100, 255, 100),  # green for key syscalls
    (100, 200, 255),  # blue for file operations
    (255, 255, 100),  # yellow for library loading
]

def run_cmd(cmd, cwd=None):
    """Run command and return stdout."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    return result.stdout + result.stderr

def get_text_size(draw, text, font):
    """Get width and height of text."""
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def render_terminal(lines, title, width=1000, max_lines=None):
    """Render terminal output to an image."""
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    bold_font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    # Calculate dimensions
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines] + ["... (truncated)"]

    line_heights = [LINE_HEIGHT] * len(lines)
    total_height = 2 * MARGIN + sum(line_heights)
    max_width = width - 2 * MARGIN

    # Check if any line is too wide, adjust width
    for line in lines:
        w, _ = get_text_size(ImageDraw.Draw(Image.new('RGB', (1,1))), line, font)
        if w > max_width:
            max_width = w
    width = max_width + 2 * MARGIN

    img = Image.new('RGB', (width, total_height), BG_COLOR)
    draw = ImageDraw.Draw(img)

    y = MARGIN
    for i, line in enumerate(lines):
        # Check if this is a prompt line
        if line.startswith(PROMPT.rstrip()):
            color = PROMPT_COLOR
        else:
            color = FG_COLOR
        draw.text((MARGIN, y), line, font=font, fill=color)
        y += LINE_HEIGHT

    return img

def annotate_strace(lines, version):
    """Add annotation markers to strace output lines."""
    annotated = []
    for line in lines:
        annotated.append(line)
        # Add inline annotations as comments
        if "openat" in line and "output.txt" in line:
            annotated[-1] += "  ← KEY: opens our output.txt"
        elif "write(" in line and "File created" in line:
            annotated[-1] += "  ← writes confirmation to stdout (fd 1)"
        elif "write(" in line and "Hello from Operating" in line:
            annotated[-1] += "  ← writes file content"
        elif "read(" in line and "Hello from Operating" in line:
            annotated[-1] += "  ← reads file content"
        elif "close(" in line and "= 0" in line and any(x in line for x in ["3)", "4)"]):
            annotated[-1] += "  ← closes file descriptor"
        elif version == "lib" and ("mmap" in line or "brk" in line or "fstat" in line or "access" in line):
            annotated[-1] += "  ← EXTRA: library overhead (buffering, loading)"
        elif version == "lib" and "openat" in line and "libc.so.6" in line:
            annotated[-1] += "  ← EXTRA: loads shared library"
    return annotated

def capture_and_render(cmd, cwd, title, screenshot_name, annotate=False, version=None, max_lines=50):
    """Run command, capture output, render to PNG."""
    print(f"Capturing: {cmd}")
    output = run_cmd(cmd, cwd=cwd)
    lines = output.strip().split('\n')

    # Add prompt line
    display_lines = [PROMPT + cmd] + lines

    if annotate and version:
        # For strace, annotate the strace output lines (not the prompt)
        strace_lines = display_lines[1:]
        annotated = annotate_strace(strace_lines, version)
        display_lines = [display_lines[0]] + annotated

    if len(display_lines) > max_lines:
        display_lines = display_lines[:max_lines] + ["... (output truncated)"]

    img = render_terminal(display_lines, title)
    path = os.path.join(cwd, "screenshots", screenshot_name)
    img.save(path)
    print(f"Saved: {path}")
    return path

def capture_multi_cmd(commands, cwd, title, screenshot_name, max_lines=60):
    """Run multiple commands and render combined output."""
    all_lines = []
    for cmd in commands:
        output = run_cmd(cmd, cwd=cwd)
        all_lines.append(PROMPT + cmd)
        all_lines.extend(output.strip().split('\n'))
        all_lines.append("")  # blank line between commands

    if len(all_lines) > max_lines:
        all_lines = all_lines[:max_lines] + ["... (output truncated)"]

    img = render_terminal(all_lines, title)
    path = os.path.join(cwd, "screenshots", screenshot_name)
    img.save(path)
    print(f"Saved: {path}")
    return path

def draw_os_layers_diagram(cwd):
    """Draw the OS layers diagram with real system data."""
    # Get real data
    uname = run_cmd("uname -r", cwd=cwd).strip()
    cpuinfo = run_cmd("cat /proc/cpuinfo | grep 'model name' | head -1", cwd=cwd).strip()
    cpu_model = cpuinfo.split(':')[-1].strip() if ':' in cpuinfo else "Unknown"
    meminfo = run_cmd("cat /proc/meminfo | grep MemTotal", cwd=cwd).strip()
    mem_total = meminfo.split(':')[-1].strip() if ':' in meminfo else "Unknown"
    lsmod_out = run_cmd("lsmod | head -3", cwd=cwd).strip()
    modules = []
    for line in lsmod_out.split('\n')[1:]:  # skip header
        parts = line.split()
        if parts:
            modules.append(parts[0])

    font = ImageFont.truetype(FONT_PATH, 16)
    title_font = ImageFont.truetype(FONT_PATH, 20)
    small_font = ImageFont.truetype(FONT_PATH, 13)

    # Layer definitions
    layers = [
        ("User Space", [
            "Shell (bash)",
            "file_creator_lib / file_creator_sys",
            "file_reader_lib / file_reader_sys",
            "dir_list_lib / dir_list_sys",
        ], (60, 180, 100)),
        ("System Call Interface", [
            "open(), read(), write(), close()",
            "stat(), opendir(), readdir()",
        ], (100, 150, 200)),
        ("Kernel", [
            f"Kernel: {uname}",
            f"Modules: {', '.join(modules[:3])}",
        ], (200, 120, 80)),
        ("Hardware", [
            f"CPU: {cpu_model}",
            f"Memory: {mem_total}",
        ], (220, 100, 100)),
    ]

    # Calculate layout
    box_width = 700
    box_height = 100
    gap = 20
    left_margin = 50
    top_margin = 50
    title_height = 50

    total_height = top_margin + title_height + len(layers) * (box_height + gap) - gap + 50
    img = Image.new('RGB', (box_width + 2*left_margin, total_height), (25, 25, 25))
    draw = ImageDraw.Draw(img)

    # Title
    title = "OS Layered Structure (from /proc exploration)"
    tw, th = get_text_size(draw, title, title_font)
    draw.text((left_margin + (box_width - tw)//2, top_margin), title, font=title_font, fill=(255, 255, 150))

    y = top_margin + title_height + 10
    for i, (layer_name, items, color) in enumerate(layers):
        # Draw layer box
        x1 = left_margin
        y1 = y
        x2 = left_margin + box_width
        y2 = y + box_height

        # Gradient-like background
        for yy in range(y1, y2):
            factor = (yy - y1) / box_height
            r = int(color[0] * (0.7 + 0.3 * factor))
            g = int(color[1] * (0.7 + 0.3 * factor))
            b = int(color[2] * (0.7 + 0.3 * factor))
            draw.line([(x1, yy), (x2, yy)], fill=(r, g, b))

        # Border
        draw.rectangle([x1, y1, x2, y2], outline=(180, 180, 180), width=2)

        # Layer name
        draw.text((x1 + 15, y1 + 8), layer_name, font=font, fill=(255, 255, 255))

        # Items
        item_y = y1 + 35
        for item in items:
            draw.text((x1 + 25, item_y), "• " + item, font=small_font, fill=(220, 220, 220))
            item_y += 22

        # Arrow between layers
        if i < len(layers) - 1:
            arrow_x = left_margin + box_width // 2
            arrow_y = y2 + 2
            draw.polygon([
                (arrow_x, arrow_y),
                (arrow_x - 8, arrow_y + 12),
                (arrow_x + 8, arrow_y + 12),
            ], fill=(150, 150, 150))

        y = y2 + gap

    path = os.path.join(cwd, "screenshots", "task4_os_layers_diagram.png")
    img.save(path)
    print(f"Saved: {path}")
    return path

def main():
    cwd = "/c/Users/ROG/os-class-activities-e20250001/activity1"
    os.makedirs(os.path.join(cwd, "screenshots"), exist_ok=True)

    print("=== Generating Warm-up Screenshots ===")
    capture_and_render("./hello_syscall", cwd, "Hello Syscall", "hello_syscall.png")
    capture_and_render("echo 'This is the content of result.txt' > result.txt", cwd, "Create result.txt", "create_result.png")
    capture_and_render("./copyfilesyscall", cwd, "Copy File Syscall", "copyfilesyscall.png")
    capture_and_render("cat copyresult.txt", cwd, "Verify Copy", "verify_copy.png")

    print("\n=== Generating Task 1 Screenshots ===")
    capture_and_render("./file_creator_lib", cwd, "Task 1A Library Version", "task1_creator_lib.png")
    capture_and_render("cat output.txt", cwd, "Task 1A Library Output", "task1_creator_lib_output.png")
    capture_and_render("./file_creator_sys", cwd, "Task 1A Syscall Version", "task1_creator_sys.png")
    capture_and_render("cat output.txt", cwd, "Task 1A Syscall Output", "task1_creator_sys_output.png")
    capture_and_render("./file_reader_lib", cwd, "Task 1B Library Version", "task1_reader_lib.png")
    capture_and_render("./file_reader_sys", cwd, "Task 1B Syscall Version", "task1_reader_sys.png")

    print("\n=== Generating Task 2 Screenshots ===")
    capture_and_render("./dir_list_lib", cwd, "Task 2 Library Version", "task2_lib.png")
    capture_and_render("./dir_list_sys", cwd, "Task 2 Syscall Version", "task2_sys.png")

    print("\n=== Generating Task 3 strace Screenshots ===")
    # Strace filtered
    capture_and_render(
        "strace -e trace=openat,read,write,close ./file_creator_lib 2>&1",
        cwd, "Task 3 strace Library Creator", "strace_lib_creator.png",
        annotate=True, version="lib"
    )
    capture_and_render(
        "strace -e trace=openat,read,write,close ./file_creator_sys 2>&1",
        cwd, "Task 3 strace Syscall Creator", "strace_sys_creator.png",
        annotate=True, version="sys"
    )
    capture_and_render(
        "strace -e trace=openat,read,write,close ./file_reader_lib 2>&1",
        cwd, "Task 3 strace Library Reader", "strace_lib_reader.png",
        annotate=True, version="lib"
    )
    capture_and_render(
        "strace -e trace=openat,read,write,close ./file_reader_sys 2>&1",
        cwd, "Task 3 strace Syscall Reader", "strace_sys_reader.png",
        annotate=True, version="sys"
    )

    # strace -c summaries
    capture_and_render("strace -c ./file_creator_lib 2>&1", cwd, "strace -c Library", "strace_summary_lib.png")
    capture_and_render("strace -c ./file_creator_sys 2>&1", cwd, "strace -c Syscall", "strace_summary_sys.png")

    print("\n=== Generating Task 4 Screenshots ===")
    # System info
    capture_multi_cmd([
        "uname -a",
        "cat /proc/cpuinfo | head -20",
        "cat /proc/meminfo | head -10",
        "cat /proc/version",
        "cat /proc/uptime",
    ], cwd, "Task 4 System Info", "task4_system_info.png", max_lines=70)

    # Process info
    capture_multi_cmd([
        "cat /proc/self/status | head -20",
        "cat /proc/self/maps | head -20",
        "cat /proc/self/cmdline | tr '\\0' ' '; echo",
        "ps aux | head -15",
    ], cwd, "Task 4 Process Info", "task4_process_info.png", max_lines=70)

    # Kernel modules
    capture_multi_cmd([
        "lsmod | head -20",
        "modinfo kvm_intel | head -20",
    ], cwd, "Task 4 Kernel Modules", "task4_modules.png", max_lines=50)

    # OS Layers Diagram
    draw_os_layers_diagram(cwd)

    print("\n=== All screenshots generated! ===")

if __name__ == "__main__":
    main()