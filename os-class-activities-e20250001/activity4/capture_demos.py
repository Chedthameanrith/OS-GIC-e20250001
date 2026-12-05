import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent


def run(command, cwd=ROOT):
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=30,
    )


def compile_and_run_cpp(version):
    source_dir = "cpp_before" if version == "before" else "cpp_after"
    source_name = "server_no_mutex.cpp" if version == "before" else "server_mutex.cpp"
    server_name = "server_no_mutex" if version == "before" else "server_mutex"
    port = 9001 if version == "before" else 9002

    (ROOT / "shared_score.txt").write_text("0\n")
    run(["g++", "-std=c++17", f"{source_dir}/{source_name}", "-o", f"{source_dir}/{server_name}", "-pthread"])
    run(["g++", "-std=c++17", f"{source_dir}/client.cpp", "-o", f"{source_dir}/client"])

    server = subprocess.Popen(
        [f"./{source_dir}/{server_name}"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    time.sleep(0.5)

    client_output = []
    processes = []
    for i in range(1, 11):
        processes.append(subprocess.Popen(
            [f"./{source_dir}/client", "127.0.0.1", f"A_{i}"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ))
    for i in range(1, 11):
        processes.append(subprocess.Popen(
            [f"./{source_dir}/client", "127.0.0.1", f"B_{i}"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ))

    for process in processes:
        stdout, _ = process.communicate(timeout=10)
        client_output.append(stdout.strip())

    time.sleep(0.5)
    server.terminate()
    try:
        server_output, _ = server.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()
        server_output, _ = server.communicate()

    final_score = (ROOT / "shared_score.txt").read_text().strip()
    return port, server_output.strip().splitlines(), client_output, final_score


def compile_and_run_java(version):
    source_dir = "java_before" if version == "before" else "java_after"
    server_class = "ScoreServerNoSync" if version == "before" else "ScoreServerSync"
    port = 9011 if version == "before" else 9012

    (ROOT / "shared_score.txt").write_text("0\n")
    run(["javac", f"{source_dir}/ScoreServerNoSync.java", f"{source_dir}/ScoreClient.java"])
    if version == "after":
        run(["javac", f"{source_dir}/ScoreServerSync.java", f"{source_dir}/ScoreClient.java"])

    server = subprocess.Popen(
        ["java", "-cp", source_dir, server_class],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    time.sleep(0.7)

    client_output = []
    processes = []
    for i in range(1, 11):
        processes.append(subprocess.Popen(
            ["java", "-cp", source_dir, "ScoreClient", "127.0.0.1", f"A_{i}"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ))
    for i in range(1, 11):
        processes.append(subprocess.Popen(
            ["java", "-cp", source_dir, "ScoreClient", "127.0.0.1", f"B_{i}"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ))

    for process in processes:
        stdout, _ = process.communicate(timeout=10)
        client_output.append(stdout.strip())

    time.sleep(0.5)
    server.terminate()
    try:
        server_output, _ = server.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()
        server_output, _ = server.communicate()

    final_score = (ROOT / "shared_score.txt").read_text().strip()
    return port, server_output.strip().splitlines(), client_output, final_score


def make_screenshot(filename, title, subtitle, server_lines, client_lines, final_score):
    width, height = 1280, 720
    image = Image.new("RGB", (width, height), (11, 18, 36))
    draw = ImageDraw.Draw(image)
    mono = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
    mono_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
    title_font = ImageFont.truetype(mono_bold, 18)
    small_font = ImageFont.truetype(mono, 12)
    header_font = ImageFont.truetype(mono_bold, 13)

    draw.text((20, 12), title, fill=(211, 222, 255), font=title_font)
    draw.text((20, 38), subtitle, fill=(138, 153, 180), font=small_font)

    draw.rounded_rectangle((20, 58, 1260, 378), radius=5, fill=(12, 25, 48), outline=(42, 72, 112))
    draw.text((32, 68), "SERVER TERMINAL", fill=(150, 220, 255), font=header_font)
    y = 92
    for line in server_lines[:18]:
        draw.text((32, y), line[:140], fill=(230, 238, 250), font=small_font)
        y += 14

    panel_width = 606
    draw.rounded_rectangle((20, 390, 625, 650), radius=5, fill=(12, 25, 48), outline=(42, 72, 112))
    draw.rounded_rectangle((655, 390, 1260, 650), radius=5, fill=(12, 25, 48), outline=(42, 72, 112))
    draw.text((32, 402), "STUDENT A CLIENT TERMINAL - 10 requests", fill=(150, 220, 255), font=header_font)
    draw.text((667, 402), "STUDENT B CLIENT TERMINAL - 10 requests", fill=(150, 220, 255), font=header_font)

    y = 426
    for line in client_lines[:10]:
        draw.text((32, y), line[:95], fill=(230, 238, 250), font=small_font)
        y += 18
    y = 426
    for line in client_lines[10:20]:
        draw.text((667, y), line[:95], fill=(230, 238, 250), font=small_font)
        y += 18

    draw.text((32, 662), f"shared_score.txt final value: {final_score}", fill=(211, 222, 255), font=header_font)
    draw.text((32, 686), "Capture: 127.0.0.1, two concurrent local client batches", fill=(138, 153, 180), font=small_font)

    image.save(ROOT / "screenshots" / filename)


def main():
    (ROOT / "screenshots").mkdir(exist_ok=True)

    port, server_lines, client_lines, final_score = compile_and_run_cpp("before")
    make_screenshot(
        "cpp_before_mutex.png",
        "AUTOMATED LOCAL RUN CAPTURE - C++ before mutex",
        f"Actual program output; 20 concurrent client requests on one machine",
        [f"C++ no-mutex server running on port {port}", *server_lines[-20:]],
        [f"{line.replace('now ', 'now ').replace('Score', 'Score')}" for line in client_lines],
        final_score,
    )

    port, server_lines, client_lines, final_score = compile_and_run_cpp("after")
    make_screenshot(
        "cpp_after_mutex.png",
        "AUTOMATED LOCAL RUN CAPTURE - C++ after mutex",
        f"Actual program output; 20 concurrent client requests on one machine",
        [f"C++ mutex server running on port {port}", *server_lines[-20:]],
        client_lines,
        final_score,
    )

    port, server_lines, client_lines, final_score = compile_and_run_java("before")
    make_screenshot(
        "java_before_synchronized.png",
        "AUTOMATED LOCAL RUN CAPTURE - Java before synchronized",
        f"Actual program output; 20 concurrent client requests on one machine",
        [f"Java no-sync server running on port {port}", *server_lines[-20:]],
        client_lines,
        final_score,
    )

    port, server_lines, client_lines, final_score = compile_and_run_java("after")
    make_screenshot(
        "java_after_synchronized.png",
        "AUTOMATED LOCAL RUN CAPTURE - Java after synchronized",
        f"Actual program output; 20 concurrent client requests on one machine",
        [f"Java synchronized server running on port {port}", *server_lines[-20:]],
        client_lines,
        final_score,
    )


if __name__ == "__main__":
    main()
