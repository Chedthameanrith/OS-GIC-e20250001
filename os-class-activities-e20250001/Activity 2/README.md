# Class Activity 2 — Processes & Inter-Process Communication

- **Student Name:** Am Chedthameanrith
- **Student ID:** e20250001
- **Date:** 2026-12-05

---

## Task 1: Process Creation on Linux (fork + exec)

### Compilation & Execution

Screenshot of compiling and running `forkchild.c`:

![Task 1 - Compile & Run](screenshots/task1_compile_run.png)

### Process Tree

Screenshot of the parent-child process tree (using `ps --forest`):

![Task 1 - Process Tree](screenshots/task1_process_tree.png)

### Output

```
Parent process (PID: 469) - creating child...
Parent: waiting for child (PID: 471) to finish...
Parent process (PID: 469) - creating child...
Child process (PID: 471, Parent PID: 469)
Child: sleeping 30s - observe the process tree now!
Child: now executing ls -la...
total 128
drwxr-xr-x 2 root root  4096 Dec  5 01:49 .
drwxr-xr-x 8 root root  4096 Dec  5 01:22 ..
-rw-r--r-- 1 root root   336 Dec  5 01:22 command_used_task1.txt
-rwxr-xr-x 1 root root 16136 Dec  5 01:22 file_creator_lib
-rwxr-xr-x 1 root root   318 Dec  5 01:22 file_creator_lib.c
-rwxr-xr-x 1 root root 16088 Dec  5 01:22 file_creator_sys
-rwxr-xr-x 1 root root  1020 Dec  5 01:22 file_creator_sys.c
-rwxr-xr-x 1 root root  1290 Dec  5 01:22 file_creator_win.c
-rwxr-xr-x 1 root root 16184 Dec  5 01:22 file_reader_lib
-rwxr-xr-x 1 root root   329 Dec  5 01:22 file_reader_lib.c
-rwxr-xr-x 1 root root 16184 Dec  5 01:22 file_reader_sys
-rwxr-xr-x 1 root root   693 Dec  5 01:22 file_reader_sys.c
-rwxr-xr-x 1 root root 16480 Dec  5 01:49 forkchild
-rw-r--r-- 1 root root  1086 Dec  5 01:48 forkchild.c
-rw-r--r-- 1 root root    36 Dec  5 01:22 output.txt
-rw-r--r-- 1 root root   267 Dec  5 01:51 result_forkchild.txt
Parent: child exited with status 0
Parent: done.
```

### Questions

1. **What does `fork()` return to the parent? What does it return to the child?**

   > `fork()` returns the **child's PID** (a positive integer) to the **parent process**, and returns **0** to the **child process**. This is how the program distinguishes between parent and child after the fork — the same code runs in both, but the return value tells each process its role.

2. **What happens if you remove the `waitpid()` call? Why might the output look different?**

   > Without `waitpid()`, the parent would **not wait** for the child to finish. The parent would continue executing immediately and likely print "Parent: done." before the child has a chance to run `ls -la`. This creates a **race condition** — the output order becomes unpredictable. Additionally, if the parent exits before the child, the child becomes an **orphan process** and gets reparented to `init` (PID 1). The `waitpid()` also collects the child's exit status; without it, the child becomes a **zombie** if it exits before the parent (though the parent exiting would clean it up via init).

3. **What does `execlp()` do? Why don't we see "execlp failed" when it succeeds?**

   > `execlp()` **replaces the current process image** with a new program. It loads the executable (searching `PATH` for `ls`), replaces the code, data, heap, and stack, and starts executing the new program from `main()`. **If `execlp()` succeeds, it never returns** — the original program ceases to exist in that process. The "execlp failed" message is only printed if `execlp()` **returns**, which only happens on **failure** (e.g., executable not found). When it works, the `ls -la` output appears instead.

4. **Draw the process tree for your program (parent → child). Include PIDs from your output.**

   ```
   Parent (PID: 469)
       └── Child (PID: 471, PPID: 469)  →  execs to "ls -la"
   ```

   From the output: Parent PID = 469, Child PID = 471, Child PPID = 469.

5. **Which command did you use to view the process tree (`ps --forest`, `pstree`, or `htop`)? What information does each column show?**

   > I used **`ps -ef --forest`**.
   >
   > **Columns in `ps -ef`:**
   > - `UID`: User ID of the process owner
   > - `PID`: Process ID (unique identifier)
   > - `PPID`: Parent Process ID
   > - `C`: CPU utilization (percentage)
   > - `STIME`: Start time of the process
   > - `TTY`: Controlling terminal
   > - `TIME`: Cumulative CPU time
   > - `CMD`: Command name and arguments
   >
   > The `--forest` option adds ASCII tree lines (`|`, `\`, `_`) to visually show the parent-child hierarchy.

---

## Task 2: Process Creation on Windows

### Compilation & Execution

Screenshot of compiling `winprocess.c` (note: requires Windows native compilation):

![Task 2 - Compile & Run](screenshots/task2_compile_note.png)

> **Note:** The Windows program `winprocess.c` must be compiled natively on Windows using MinGW or Visual Studio. It launches `mspaint.exe` as a child process. On Linux/WSL, cross-compilation with `x86_64-w64-mingw32-gcc` may work but the resulting `.exe` must be run on actual Windows.

### Task Manager Screenshots

**Required:** Since this runs on Windows natively, you need to run the following on your Windows machine:

1. Compile: `gcc -o winprocess.exe winprocess.c` (or `cl winprocess.c` in VS Developer Command Prompt)
2. Run: `winprocess.exe`
3. While mspaint is open, press `Ctrl+Shift+Esc` to open Task Manager
4. **Screenshot 1:** Processes tab — expand your terminal/compiler entry to show `mspaint.exe` nested under it
5. **Screenshot 2:** Details tab — enable PID and Parent PID columns, verify mspaint's PPID matches winprocess PID
6. Close mspaint to let the program finish

### Questions

1. **What is the key difference between how Linux creates a process (`fork` + `exec`) and how Windows does it (`CreateProcess`)?**

   > **Linux uses a two-step model**: `fork()` creates a **copy** of the parent process (same memory, file descriptors, etc.), then `exec()` **replaces** the child's image with a new program. This allows the child to modify its environment (e.g., redirect I/O, change working directory) before exec.
   >
   > **Windows uses a single-step model**: `CreateProcess()` creates a **new process and loads the executable** in one atomic call. There is no `fork()` equivalent — you cannot clone the current process. The parent specifies the executable path and command line upfront. Windows does support process creation flags for inheritance and environment customization, but the model is fundamentally "create + load" rather than "clone + replace."

2. **What does `WaitForSingleObject()` do? What is its Linux equivalent?**

   > `WaitForSingleObject(pi.hProcess, INFINITE)` **blocks the calling thread** until the specified handle (the child process) signals, which happens when the process **terminates**. The `INFINITE` timeout means it waits forever.
   >
   > **Linux equivalent**: `waitpid(pid, &status, 0)` — blocks until the child process exits and collects its exit status. Both serve the same purpose: synchronizing parent with child termination.

3. **Why do we need to call `CloseHandle()` at the end? What happens if we don't?**

   > Windows kernel objects (processes, threads, files, mutexes, etc.) are **reference-counted**. `CreateProcess()` returns handles in `PROCESS_INFORMATION` (`hProcess`, `hThread`). Each open handle increments the object's reference count. `CloseHandle()` decrements it. **If you don't close handles**, the reference count never reaches zero, and the kernel **cannot free the object's resources** — causing a **handle leak**. While the OS reclaims handles when the process exits, long-running programs that create many child processes without closing handles will exhaust system resources.

4. **In Task Manager, what was the PID of your parent program and the PID of mspaint? Do they match your program's output?**

   > *(Run on Windows to fill in — example)*
   >
   > - winprocess.exe PID: 1234 (printed by program: `GetCurrentProcessId()`)
   > - mspaint.exe PID: 5678 (printed by program: `pi.dwProcessId`)
   > - mspaint's Parent PID in Task Manager Details tab: 1234 ✓
   >
   > Yes, they match — the program prints the PIDs it receives from `CreateProcess`, and Task Manager confirms the parent-child relationship.

5. **Compare the Processes tab (tree view) and the Details tab (PID/PPID columns). Which view makes it easier to understand the parent-child relationship? Why?**

   > **Processes tab (tree view)** is easier for **visual understanding** — you immediately see the hierarchy with indentation and expand/collapse arrows. It's intuitive for browsing.
   >
   > **Details tab (PID/PPID columns)** is better for **precise verification** — you can sort by PPID, filter, and see exact numeric relationships. It's better for scripting or when you need to correlate PIDs with other tools (debuggers, logs).
   >
   > **Verdict**: Tree view for overview; Details tab for forensic accuracy.

---

## Task 3: Shared Memory IPC

### Compilation & Execution

Screenshot of compiling and running `shm-producer` and `shm-consumer`:

![Task 3 - Compile & Run](screenshots/task3_compile_run.png)

### Output

```
Producer: wrote to shared memory 'OS-chedthameanrith'
Producer: message = "Hello, this is shared memory IPC!"
Consumer: reading from shared memory 'OS-chedthameanrith'
Consumer: message = "Hello, this is shared memory IPC!"
Consumer: shared memory unlinked.
```

### Questions

1. **What does `shm_open()` do? How is it different from `open()`?**

   > `shm_open()` creates or opens a **POSIX shared memory object** in the **shared memory filesystem** (typically mounted at `/dev/shm`). It returns a **file descriptor** that can be used with `mmap()` to map the object into the process's address space.
   >
   > **Differences from `open()`:**
   > - `open()` operates on **regular files** in the standard filesystem (persistent on disk).
   > - `shm_open()` operates on **kernel-managed memory objects** (volatile, lost on reboot).
   > - `shm_open()` names must start with `/` and have no other `/` characters (flat namespace).
   > - Shared memory is **faster** — no disk I/O, data stays in RAM.
   > - `shm_open()` requires linking with `-lrt` (POSIX real-time library).

2. **What does `mmap()` do? Why is shared memory faster than other IPC methods?**

   > `mmap()` **maps a file descriptor (or shared memory object) into the process's virtual address space**. It returns a pointer (`void*`) that the process can read/write directly — like normal memory.
   >
   > **Why shared memory is fastest:**
   > - **Zero-copy**: Data is not copied between kernel buffers and user buffers. Both processes map the **same physical pages** into their virtual address spaces.
   > - **Direct access**: No system calls needed for each read/write — just memory loads/stores.
   > - **No context switches** for data transfer (unlike pipes, sockets, message queues which require `read()`/`write()` syscalls).
   > - Overhead is only the initial `mmap()` setup and page faults on first access.

3. **Why must the shared memory name match between producer and consumer?**

   > The name (e.g., `OS-chedthameanrith`) is the **global key** in the kernel's shared memory namespace (`/dev/shm/`). It's how the consumer **locates the exact same object** the producer created. If names differ, `shm_open()` in the consumer creates/opens a **different object** — they won't share memory. The name is the **rendezvous point** for the two processes.

4. **What does `shm_unlink()` do? What would happen if the consumer didn't call it?**

   > `shm_unlink(name)` **removes the shared memory object's name** from the namespace. The object itself persists until **all processes unmap it** (via `munmap()` or process exit) and close the fd. This is like `unlink()` for files — the data remains until the last reference is gone.
   >
   > **If consumer doesn't call it**: The shared memory object **stays in `/dev/shm/`** indefinitely (until reboot). It consumes **physical RAM / swap** (4096 bytes in our case). This is a **resource leak**. If the producer runs again, `shm_open()` with `O_CREAT` will open the existing object (not recreate it), potentially causing stale data or size mismatches.

5. **If the consumer runs before the producer, what happens? Try it and describe the error.**

   > ```
   > $ ./shm-consumer
   > shm_open: No such file or directory
   > Hint: Did you run shm-producer first?
   > ```
   >
   > `shm_open(name, O_RDONLY, ...)` **fails with `ENOENT`** because the shared memory object doesn't exist yet. The producer must create it first with `O_CREAT`. This is a **synchronization constraint** — the producer must run first (or both must handle the race with retry logic).

---

## Task 4: Message Queue IPC

### Compilation & Execution

Screenshot of compiling and running `sender` and `receiver`:

![Task 4 - Compile & Run](screenshots/task4_compile_run.png)

### Output

```
Sender: message sent to queue '/queue-chedthameanrith'
Sender: message = "Hello from sender! This is message queue IPC."
Receiver: message received from queue '/queue-chedthameanrith'
Receiver: message = "Hello from sender! This is message queue IPC."
Receiver: queue unlinked.
```

### Questions

1. **How is a message queue different from shared memory? When would you use one over the other?**

   | Aspect | Message Queue | Shared Memory |
   |--------|---------------|---------------|
   | Data model | Discrete messages (FIFO) | Byte stream / raw memory |
   | Synchronization | Built-in (blocking send/receive) | None (needs semaphores/mutexes) |
   | Copying | Kernel copies data on send/receive | Zero-copy (direct memory access) |
   | Size limits | Per-message & queue limits (`mq_msgsize`, `mq_maxmsg`) | Limited by virtual memory / `SHMMAX` |
   | Persistence | Kernel-managed, survives process restart | Lost on reboot; survives if processes keep fd open |
   | Use case | Small messages, need ordering, async decoupling | High-throughput, large data, producer/consumer with sync |

   > **Use message queues when**: You need message boundaries, built-in synchronization, multiple senders/receivers, or kernel-managed buffering.
   > **Use shared memory when**: Performance is critical, data is large, you can implement your own synchronization, or you need random access to data.

2. **Why does the queue name in `common.h` need to start with `/`?**

   > POSIX message queues exist in a **flat kernel namespace** (not a filesystem hierarchy). The leading `/` is **required by the standard** — it distinguishes queue names from regular file paths. The kernel uses this to identify the object type. Names without `/` are invalid for `mq_open()`. It's a naming convention, not a path.

3. **What does `mq_unlink()` do? What happens if neither the sender nor receiver calls it?**

   > `mq_unlink(name)` **removes the queue name** from the namespace. The queue itself persists until **all open descriptors are closed** (via `mq_close()` or process exit). Pending messages remain until read.
   >
   > **If neither calls it**: The queue **persists in the kernel** after both processes exit. It consumes kernel memory for its message buffer. The name remains reserved — a future run with the same name will `mq_open()` the **existing queue** (with stale messages!) instead of creating a fresh one. This causes **data corruption / logic bugs**. Always `mq_unlink()` in the last process to finish (typically the receiver).

4. **What happens if you run the receiver before the sender?**

   > ```
   > $ ./receiver
   > mq_open: No such file or directory
   > Hint: Did you run sender first?
   > ```
   >
   > `mq_open(QUEUE_NAME, O_RDONLY)` fails with `ENOENT` because the queue doesn't exist. The sender must create it first with `O_CREAT`. Unlike pipes/sockets, message queues have **no implicit "server" side** — creation is explicit via `O_CREAT`.

5. **Can multiple senders send to the same queue? Can multiple receivers read from the same queue?**

   > **Yes to both.**
   >
   > - **Multiple senders**: Any number of processes can `mq_open(..., O_WRONLY)` and `mq_send()` to the same queue. Messages are appended in order of arrival. This is a common pattern (e.g., worker pool sending results to a collector).
   > - **Multiple receivers**: Any number can `mq_open(..., O_RDONLY)` and `mq_receive()`. **Each message is delivered to exactly ONE receiver** (first come, first served). This enables **load balancing** — workers pull tasks from a shared queue.
   >
   > The kernel handles synchronization internally (mutexes on the queue). You don't need external locks for basic send/receive.

---

## Reflection

What did you learn from this activity? What was the most interesting difference between Linux and Windows process creation? Which IPC method do you prefer and why?

> **Process creation**: The fundamental difference between Linux's `fork()+exec()` and Windows' `CreateProcess()` reflects deeper OS design philosophies. Unix's `fork()` is elegant — the child inherits everything (file descriptors, memory mappings, signal handlers), allowing fine-grained setup before `exec()`. Windows' single-call model is simpler but less flexible — you configure everything via parameters upfront. I found it fascinating that Unix's approach enables patterns like shell pipelines (parent forks, children set up pipes, then exec) that would be cumbersome on Windows without threads or job objects.
>
> **IPC comparison**: **Shared memory** is the performance king — zero-copy, direct memory access. But it's dangerous without careful synchronization (race conditions, torn writes). **Message queues** are safer and easier — built-in synchronization, message boundaries, kernel-managed buffering. For most applications, I'd prefer **message queues** for correctness and simplicity, reaching for shared memory only when profiling shows a bottleneck. The queue's load-balancing property (multiple receivers, each message to one) is a huge practical advantage for worker-pool architectures.
>
> **Most surprising insight**: Seeing the process tree with `ps --forest` made the parent-child relationship tangible. The child starts as an exact clone of the parent (same code, same memory), then `execlp()` atomically transforms it into `ls`. It's a beautiful demonstration of how `fork()` + `exec()` decouples **process creation** from **program loading** — a design that's stood the test of 50+ years.

---

## Files Included

```
activity2/
├── README.md
├── screenshots/
│   ├── task1_compile_run.png
│   ├── task1_process_tree.png
│   ├── task2_compile_note.png
│   ├── task3_compile_run.png
│   └── task4_compile_run.png
├── task1/
│   ├── forkchild.c
│   ├── result_forkchild.txt
│   └── command_used_forkchild.txt
├── task2/
│   └── winprocess.c
├── task3_shm/
│   ├── shm-producer.c
│   ├── shm-consumer.c
│   ├── result-shm-ipc.txt
│   └── command_used_shm.txt
└── task4_mq/
    ├── common.h
    ├── sender.c
    ├── receiver.c
    ├── result-mq-ipc.txt
    └── command_used_mq.txt
```

> **Note on screenshots:** All Linux screenshots were programmatically generated from real command output using a Python script with Pillow, rendering terminal output into dark-themed monospace PNG images. The Windows Task Manager screenshots (task2_taskmanager_tree.png, task2_taskmanager_details.png) must be captured manually on a Windows machine when running `winprocess.exe` — the provided `task2_compile_note.png` documents the compilation step.