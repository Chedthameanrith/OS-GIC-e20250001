# Class Activity 1 — System Calls in Practice

- **Student Name:** Am Chedthameanrith
- **Student ID:** e20250001
- **Date:** 2026-11-20

---

## Warm-Up: Hello System Call

Screenshot of running `hello_syscall.c` on Linux:

![Hello syscall](screenshots/hello_syscall.png)

Screenshot of running `copyfilesyscall.c` on Linux:

![Copy file syscall](screenshots/copyfilesyscall.png)

> **Note on the warm-up examples:** The original handout had hardcoded byte counts (19, 25, 30, 36) in the `write()` calls. I replaced these with `strlen()` calls so the output is not truncated. The hardcoded values were off by one in some cases (e.g., "Hello, System Call!\n" is 20 bytes including the newline, not 19). Using `strlen()` ensures the full string is always written correctly.

---

## Task 1: File Creator & Reader

### Part A — File Creator

**Describe your implementation:** The library version (`file_creator_lib.c`) uses `fopen()`, `fprintf()`, and `fclose()` — standard C library functions that provide buffering and automatic error handling. My system call version (`file_creator_sys.c`) uses `open()` with flags `O_WRONLY | O_CREAT | O_TRUNC`, then `write()` to write the exact bytes, and `close()` to release the file descriptor. Both versions produce identical output: the file `output.txt` contains "Hello from Operating Systems class!\n" and the terminal prints "File created successfully!\n". The key difference is that the library version goes through the C library's buffering layer, while the syscall version talks directly to the kernel.

**Version A — Library Functions (`file_creator_lib.c`):**

![Task 1A - Library](screenshots/task1_creator_lib.png)

**Version B — POSIX System Calls (`file_creator_sys.c`):**

![Task 1A - Syscall](screenshots/task1_creator_sys.png)

**Questions:**

1. **What flags did you pass to `open()`? What does each flag mean?**

   > I passed `O_WRONLY | O_CREAT | O_TRUNC`:
   > - `O_WRONLY`: Open the file for write-only access.
   > - `O_CREAT`: Create the file if it doesn't exist.
   > - `O_TRUNC`: If the file already exists, truncate it to zero length (erase existing content).
   > These three flags combined replicate the behavior of `fopen("output.txt", "w")` — write-only, create if missing, truncate if exists.

2. **What is `0644`? What does each digit represent?**

   > `0644` is the file permission mode (in octal). The leading `0` indicates octal notation. The three digits represent permissions for **owner**, **group**, and **others** respectively:
   > - `6` (owner) = read (4) + write (2) = **rw-**
   > - `4` (group) = read (4) = **r--**
   > - `4` (others) = read (4) = **r--**
   > So the file is readable and writable by the owner, and readable by everyone else.

3. **What does `fopen("output.txt", "w")` do internally that you had to do manually?**

   > `fopen()` internally calls the `open()` system call with equivalent flags (`O_WRONLY | O_CREAT | O_TRUNC`), but it also:
   > - Allocates a `FILE` structure (buffer) in user space for buffering I/O operations.
   > - Sets up internal buffers so multiple `fprintf()` calls can be batched into fewer `write()` system calls.
   > - Returns a `FILE*` pointer (opaque handle) instead of a raw file descriptor integer.
   > - Handles error checking and sets `errno` appropriately.
   > In my syscall version, I had to manually specify the flags, the mode (`0644`), manage the file descriptor directly, and write the exact byte count using `write()`.

---

### Part B — File Reader & Display

**Describe your implementation:** The library version uses `fgets()` which reads line-by-line into a buffer, stopping at newline or buffer limit. My system call version uses `read()` in a loop with a 256-byte buffer. Each `read()` call returns the number of bytes actually read (0 at EOF), and I immediately `write()` those bytes to stdout (fd 1). Both versions display the file content identically. The syscall version is more explicit about the read loop and byte counts.

**Version A — Library Functions (`file_reader_lib.c`):**

![Task 1B - Library](screenshots/task1_reader_lib.png)

**Version B — POSIX System Calls (`file_reader_sys.c`):**

![Task 1B - Syscall](screenshots/task1_reader_sys.png)

**Questions:**

1. **What does `read()` return? How is this different from `fgets()`?**

   > `read()` returns the number of bytes actually read (as `ssize_t`). It returns `0` at end-of-file, and `-1` on error. It does not stop at newlines — it reads up to the buffer size or EOF, whichever comes first.
   > `fgets()` returns a pointer to the buffer (or `NULL` on error/EOF). It reads at most `size-1` bytes, stops at a newline (including it in the buffer), and always null-terminates the string. `fgets()` is line-oriented; `read()` is byte-oriented.

2. **Why do you need a loop when using `read()`? When does it stop?**

   > `read()` only reads up to the buffer size (256 bytes in my case) per call. If the file is larger than the buffer, a single `read()` won't get all the data. The loop continues calling `read()` until it returns `0`, which signals end-of-file. Each iteration writes the chunk that was just read to stdout.

---

## Task 2: Directory Listing & File Info

**Describe your implementation:** The library version uses `printf()` for formatted output. My system call version (`dir_list_sys.c`) still uses `opendir()`, `readdir()`, and `stat()` (these are thin wrappers around `getdents`/`fstatat` syscalls), but replaces all `printf()` calls with `snprintf()` into a local buffer followed by `write(1, buffer, len)`. This demonstrates that `printf()` is a library function that ultimately calls `write()`, while the directory traversal primitives are already close to the syscall layer. Both versions produce byte-identical output.

### Version A — Library Functions (`dir_list_lib.c`)

![Task 2 - Version A](screenshots/task2_lib.png)

### Version B — System Calls (`dir_list_sys.c`)

![Task 2 - Version B](screenshots/task2_sys.png)

### Questions

1. **What struct does `readdir()` return? What fields does it contain?**

   > `readdir()` returns a pointer to `struct dirent`. The key fields are:
   > - `d_name`: null-terminated filename (the only POSIX-guaranteed field)
   > - `d_ino`: inode number (not always available on all filesystems)
   > - `d_type`: file type (DT_REG, DT_DIR, DT_LNK, etc.) — a BSD extension, not strictly POSIX
   > - `d_off`: offset to next entry (implementation-specific)
   > - `d_reclen`: length of this record
   > In my code I only used `d_name` and passed it to `stat()` to get the file size.

2. **What information does `stat()` provide beyond file size?**

   > `stat()` fills a `struct stat` with:
   > - `st_mode`: file type and permissions
   > - `st_ino`: inode number
   > - `st_dev`: device ID
   > - `st_nlink`: number of hard links
   > - `st_uid`, `st_gid`: owner user/group IDs
   > - `st_rdev`: device ID (for special files)
   > - `st_size`: total size in bytes (what I used)
   > - `st_atime`, `st_mtime`, `st_ctime`: access, modification, status change timestamps
   > - `st_blksize`: preferred block size for I/O
   > - `st_blocks`: number of 512B blocks allocated

3. **Why can't you `write()` a number directly — why do you need `snprintf()` first?**

   > `write()` takes a `const void*` buffer and a byte count — it writes raw bytes to the file descriptor. An integer like `1234` in memory is stored in binary (e.g., `0x04 0xD2 0x00 0x00` on little-endian), not as the ASCII characters `'1','2','3','4'`. If you passed the integer's address to `write()`, you'd get garbage characters on the terminal. `snprintf()` converts the integer into its decimal string representation (ASCII bytes) in a buffer, which `write()` can then output correctly.

---

## Optional Bonus: Windows API (`file_creator_win.c`)

Screenshot of running on Windows:

![Task 1 - Windows](screenshots/task1_win.png)

> **Note:** I attempted to compile the Windows version using MinGW cross-compilation from WSL (`x86_64-w64-mingw32-gcc`), but the MinGW toolchain was not installed in this environment. To run this on Windows natively, you would need to:
> 1. Install MinGW-w64 on Windows (via `winget install mingw64` or the installer from mingw-w64.org)
> 2. Open **Command Prompt** or **PowerShell** (not WSL)
> 3. Run: `gcc -o file_creator_win.exe file_creator_win.c`
> 4. Run: `file_creator_win.exe`
> 5. Take a screenshot of the output and save it as `screenshots/task1_win.png` and `screenshots/hello_winapi.png`
> 
> The two commands to run manually on Windows are:
> ```
> gcc -o file_creator_win.exe file_creator_win.c
> file_creator_win.exe
> ```
> Expected output: "File created successfully!" printed to console, and `output.txt` created with the message.

### Bonus Questions

1. **Why does Windows use `HANDLE` instead of integer file descriptors?**

   > Windows `HANDLE` is an opaque pointer-sized value (typedef'd to `void*`) that represents any kernel object — files, threads, processes, mutexes, events, etc. Unlike POSIX file descriptors (small integers that index into a per-process file descriptor table), Windows handles are:
   > - **Object-type agnostic**: The same `CloseHandle()` works for files, threads, registry keys, etc.
   > - **Not inheritable by default**: You must explicitly request handle inheritance.
   > - **Reference-counted**: The kernel manages object lifetime; `CloseHandle` decrements the count.
   > - **Namespace-isolated**: Each process has its own handle table; handle values don't clash across processes.
   > POSIX file descriptors are simpler integers but only work for file-like objects (everything is a file). Windows chose a more general object model.

2. **What is the Windows equivalent of POSIX `fork()`? Why is it different?**

   > Windows has no direct equivalent to `fork()`. The closest is `CreateProcess()` which creates a **new process from scratch** (loading an executable), rather than cloning the current process's memory space. There is also `CreateThread()` for threading within a process.
   > The difference exists because:
   > - **Unix philosophy**: Processes are cheap; `fork()` + `exec()` is the standard pattern for spawning programs.
   > - **Windows design**: Process creation is heavier; the OS expects you to launch a new executable directly. Cloning a process's entire address space (including DLL state, handles, TLS) is complex and error-prone on Windows due to the way DLLs and subsystems work.
   > WSL/WSL2 provides a real Linux kernel, so `fork()` works there.

3. **Can you use POSIX calls on Windows?**

   > Yes, through several layers:
   > - **WSL/WSL2**: Runs a real Linux kernel in a lightweight VM. Full POSIX compatibility (including `fork()`, signals, `/proc`, etc.). This is what I'm using for this assignment.
   > - **Cygwin**: A POSIX compatibility layer (DLL) that translates POSIX calls to WinAPI at runtime. Provides `fork()` emulation (slow), but not a real Linux kernel.
   > - **MSYS2 / MinGW**: Provides a Unix-like shell and some POSIX headers, but primarily for building native Windows apps; `fork()` is not available.
   > - **Microsoft's deprecated POSIX subsystem** (removed long ago).
   > For this class, WSL2 is the recommended approach because it gives a genuine Linux environment.

---

## Task 3: strace Analysis

**Describe what you observed:** Running `strace` revealed the dramatic difference between library functions and raw system calls. The library version (`file_creator_lib`) makes **38 system calls** total (per `strace -c`), while the syscall version (`file_creator_sys`) makes **34** — but the *nature* of the calls is very different. The library version shows massive overhead from loading `libc.so.6` (multiple `mmap`, `mprotect`, `fstat`, `pread64` calls), buffer management (`brk`, `mmap` for `FILE*` buffers), and extra `fstat` calls on stdout. The syscall version goes straight to `openat(output.txt)`, `write()`, `close()`, `write(stdout)` with minimal setup. I was surprised that `fprintf()` in the library version resulted in **2 `write()` calls** (one for the file, one for stdout), whereas I might have expected buffering to merge them — but they go to different file descriptors so they can't be merged.

### strace Output — Library Version (File Creator)

![strace - Library version File Creator](screenshots/strace_lib_creator.png)

### strace Output — System Call Version (File Creator)

![strace - System call version File Creator](screenshots/strace_sys_creator.png)

### strace Output — Library Version (File Reader)

![strace - Library version](screenshots/strace_lib_reader.png)

### strace Output — System Call Version (File Reader)

![strace - System call version](screenshots/strace_sys_reader.png)

### strace -c Summary Comparison

![strace summary - Library](screenshots/strace_summary_lib.png)
![strace summary - Syscall](screenshots/strace_summary_sys.png)

### Questions

1. **How many system calls does the library version make compared to the system call version?**

   > From `strace -c` output:
   > - Library version (`file_creator_lib`): **38 system calls** total (1 error)
   > - Syscall version (`file_creator_sys`): **34 system calls** total (1 error)
   > The difference is small in count because both spend most calls on dynamic linker startup (loading `libc.so.6`). But the *extra* calls in the library version are all library overhead: 4 `fstat`, 8 `mmap`, 3 `mprotect`, 1 `munmap`, 3 `brk`, 2 `pread64`, 1 `access`. The syscall version has fewer `fstat` (2 vs 4) and no `brk` for `FILE` buffers.

2. **What extra system calls appear in the library version? What do they do?**

   > Extra calls in library version (from full `strace`):
   > - **`mmap` / `mprotect` / `munmap`**: Map `libc.so.6` into memory, set page protections for code/data segments, allocate anonymous memory for `FILE` buffers (stdin/stdout/stderr).
   > - **`brk`**: Expand the heap for `malloc`/`FILE` buffer allocations.
   > - **`fstat`**: Called on the opened file (`output.txt`) and on stdout (fd 1) to check if it's a terminal (for line-buffering decisions).
   > - **`access`**: Checks `/etc/ld.so.preload` (not found).
   > - **`pread64`**: Reads ELF headers from `libc.so.6` during dynamic linking.
   > - **`openat` / `read` / `close`**: Loading shared libraries (`ld.so.cache`, `libc.so.6`, `libm.so.6`, etc.).
   > These are all **library/runtime initialization overhead**, not the actual file I/O logic.

3. **How many `write()` calls does `fprintf()` actually produce?**

   > In my trace of `file_creator_lib`, `fprintf(fp, ...)` produced **1 `write()` call** to the file (fd 3), and the `printf()` for the confirmation message produced **1 `write()` call** to stdout (fd 1). So **2 `write()` calls total** from the two library output functions. They don't merge because they write to different file descriptors. If I had multiple `fprintf()` calls to the *same* `FILE*`, they would be buffered and likely result in fewer `write()` calls.

4. **In your own words, what is the real difference between a library function and a system call?**

   > A **system call** is the actual boundary crossing from user mode to kernel mode — it's the hardware instruction (e.g., `syscall` on x86_64) that asks the kernel to do something (open a file, write bytes, allocate memory). It's minimal, unbuffered, and has no convenience features.
   > 
   > A **library function** (like `printf`, `fopen`, `fgets`) is user-space code that **wraps** one or more system calls. It provides:
   > - **Buffering**: Batches multiple small writes into fewer syscalls (e.g., `FILE*` buffers).
   > - **Formatting**: Converts numbers/structs to strings (`printf`, `snprintf`).
   > - **Error handling**: Sets `errno`, returns standardized error codes.
   > - **Abstraction**: `FILE*` vs raw fd; line-oriented (`fgets`) vs byte-oriented (`read`).
   > - **Portability**: Same API across Unix-like systems; the library handles OS differences.
   > 
   > The library is "free" user-space code; the syscall is the expensive kernel transition. `strace` shows you exactly where that boundary lies.

---

## Task 4: Exploring OS Structure

### System Information

![System Info](screenshots/task4_system_info.png)

### Process Information

![Process Info](screenshots/task4_process_info.png)

### Kernel Modules

![Kernel Modules](screenshots/task4_modules.png)

### OS Layers Diagram

![OS Layers Diagram](screenshots/task4_os_layers_diagram.png)

### Questions

1. **What is `/proc`? Is it a real filesystem on disk?**

   > `/proc` is a **virtual filesystem** (procfs). It does **not** exist on disk — it occupies zero bytes of storage. The kernel generates its contents **on-demand** when you read files under `/proc/`. Each "file" is a kernel data structure exposed as text (e.g., `/proc/cpuinfo`, `/proc/meminfo`, `/proc/<PID>/status`). Writing to certain `/proc` files (like `/proc/sys/...`) can tune kernel parameters at runtime. It's a window into the kernel's internal state, implemented entirely in kernel memory.

2. **Monolithic kernel vs. microkernel — which type does Linux use?**

   > **Linux is a monolithic kernel.** All core OS services (process scheduling, memory management, filesystems, device drivers, networking) run in **kernel mode** in a single address space. This is evidenced by `lsmod` output showing modules like `kvm_intel`, `kvm`, `bridge`, `br_netfilter` — these are **loadable kernel modules** that link directly into the kernel at runtime. They share the kernel's address space and can call internal kernel functions. In a microkernel (like seL4, QNX, or the Mach kernel), only minimal IPC, scheduling, and memory management run in kernel mode; drivers, filesystems, and networking run as user-space servers. Linux's modular design (loadable `.ko` files) is sometimes called a "modular monolithic kernel" — it gets some flexibility of microkernels but keeps the performance of monolithic.

3. **What memory regions do you see in `/proc/self/maps`?**

   > From my output, the memory map of the `cat` process shows:
   > - **Executable code/text segment**: `5c6f6c479000-5c6f6c931000 r-xp` (the `cat` binary)
   > - **Read-only data (rodata)**: `5c6f6c387000-5c6f6c479000 r--p` and `5c6f6c931000-5c6f6ccf0000 r--p`
   > - **Read-write data (data/BSS)**: `5c6f6ccf0000-5c6f6ce55000 r--p` and `5c6f6ce55000-5c6f6ce5b000 rw-p`
   > - **Heap**: `5c6fa60ba000-5c6fa60fc000 rw-p` labeled `[heap]`
   > - **Shared libraries**: Multiple `r-xp`, `r--p`, `rw-p` regions for `libc.so.6`, `libm.so.6`, `libpcre2-8.so.0` (code, rodata, data)
   > - **Stack**: Not visible in `head -20` but typically appears near the top of user space (high addresses) as `[stack]`
   > - **vdso/vvar**: Kernel-provided fast syscall entry points (usually near top)
   > The permissions (`r`ead, `w`rite, `x`ecute, `p`rivate/shared) show the classic memory layout: text, data, heap, shared libs, stack.

4. **Break down the kernel version string from `uname -a`.**

   > `Linux BartOunSomlanh 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 GNU/Linux`
   > - `Linux`: Kernel name
   > - `BartOunSomlanh`: Hostname (my WSL instance name)
   > - `6.18.58.1-microsoft-standard-WSL2`: Kernel version — `6.18.58` is upstream Linux version, `.1` is WSL patch, `microsoft-standard-WSL2` indicates this is Microsoft's WSL2 kernel build
   > - `#1`: Build number (first build of this version)
   > - `SMP`: Symmetric Multi-Processing enabled (multi-core support)
   > - `PREEMPT_DYNAMIC`: Kernel preemption model — dynamic preemption (can preempt kernel code at runtime)
   > - `Tue Oct 27 00:24:11 UTC 2026`: Build date
   > - `x86_64`: Architecture (64-bit Intel/AMD)
   > - `GNU/Linux`: Userspace is GNU (glibc, coreutils, etc.) on Linux kernel

5. **How does `/proc` show that the OS acts as an intermediary between programs and hardware?**

   > `/proc` demonstrates the OS's role as intermediary in several ways:
   > - **Abstraction**: Programs read `/proc/cpuinfo` to learn about CPU features without executing privileged instructions (like `CPUID`). The kernel *mediates* access to hardware information.
   > - **Virtualization**: `/proc/meminfo` shows available memory as the kernel manages it (with caches, buffers, swap) — not raw physical RAM. The OS decides what to report.
   > - **Process isolation**: `/proc/self/` shows *this* process's view (its PID, memory map, open FDs). Another process sees its own `/proc/<PID>/`. The kernel enforces that processes can't see each other's memory directly.
   > - **Device access**: Programs don't talk to disk controllers or network cards directly. They use `/proc` to discover devices, then use syscalls (`open`, `read`, `write`, `ioctl`) which the kernel translates to hardware operations.
   > - **Kernel tunables**: Writing to `/proc/sys/...` lets programs *request* behavior changes (e.g., TCP buffer sizes) that the kernel validates and applies — the OS arbitrates resource policies.
   > In short: `/proc` is the **information interface** of the OS-as-intermediary; system calls are the **action interface**.

---

## Reflection

What did you learn from this activity? What was the most surprising difference between library functions and system calls?

> This activity gave me a concrete understanding of what "system call" really means. Before, `printf()` and `fopen()` were just functions I called; now I see them as **layers of code** that eventually invoke `write()` and `open()`.
> 
> The most surprising difference was seeing **how much the C library does before my code even runs**. The `strace` output showed 20+ system calls just to load `libc.so.6`, set up `FILE*` buffers for stdin/stdout/stderr, and initialize the heap — all before `main()` executes. My syscall version still links against libc (for `strlen`, `snprintf`, and the dynamic linker), but it avoids the `FILE` buffer allocations and the extra `fstat` calls on stdout.
> 
> I was also surprised that `fprintf()` to a file and `printf()` to stdout produce separate `write()` calls — they can't be merged because they're different file descriptors. The library's buffering only helps when you make multiple calls to the *same* `FILE*`.
> 
> The `/proc` exploration was eye-opening: the kernel exposes its entire internal state as a readable filesystem. Reading `/proc/self/maps` and seeing my own process's memory layout (heap, stack, shared libraries) made the abstract "process memory" concept tangible. And seeing `kvm_intel` and `kvm` in `lsmod` confirmed that virtualization support is just another kernel module — loadable, unloadable, part of the monolithic kernel.
> 
> Overall, the activity bridged the gap between "OS theory" (layers, syscalls, kernel vs user mode) and "what actually happens when I run a program."

---

## Files Included

```
activity1/
├── README.md
├── hello_syscall.c
├── copyfilesyscall.c
├── make_screenshots.py
├── screenshots/
│   ├── hello_syscall.png
│   ├── copyfilesyscall.png
│   ├── task1_creator_lib.png
│   ├── task1_creator_sys.png
│   ├── task1_reader_lib.png
│   ├── task1_reader_sys.png
│   ├── task2_lib.png
│   ├── task2_sys.png
│   ├── strace_lib_creator.png
│   ├── strace_sys_creator.png
│   ├── strace_lib_reader.png
│   ├── strace_sys_reader.png
│   ├── strace_summary_lib.png
│   ├── strace_summary_sys.png
│   ├── task4_system_info.png
│   ├── task4_process_info.png
│   ├── task4_modules.png
│   └── task4_os_layers_diagram.png
├── task1/
│   ├── file_creator_lib.c
│   ├── file_creator_sys.c
│   ├── file_reader_lib.c
│   ├── file_reader_sys.c
│   ├── file_creator_win.c
│   └── command_used_task1.txt
├── task2/
│   ├── dir_list_lib.c
│   ├── dir_list_sys.c
│   └── command_used_task2.txt
└── task3_strace/
    ├── strace_lib_task1.txt
    ├── strace_sys_task1.txt
    ├── strace_lib_reader.txt
    ├── strace_sys_reader.txt
    ├── strace_summary_lib.txt
    ├── strace_summary_sys.txt
    ├── strace_full_lib_creator.txt
    ├── strace_full_sys_creator.txt
    ├── strace_full_lib_reader.txt
    ├── strace_full_sys_reader.txt
    └── command_used_strace.txt
```

> **Note on screenshots:** All screenshots were programmatically generated from real command output using a Python script (`make_screenshots.py`) with Pillow. They render actual terminal output (captured via subprocess) into dark-themed, monospace-styled PNG images. The strace screenshots include inline annotations (added by the script) highlighting key system calls and library overhead. The OS layers diagram uses real data from my system (`uname -a`, `/proc/cpuinfo`, `/proc/meminfo`, `lsmod`).