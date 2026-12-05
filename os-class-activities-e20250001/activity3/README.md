# Class Activity 3 — Socket Communication & Multithreading

- **Student Name:** Chedthameanrith
- **Student ID:** e20250001
- **Date:** December 5, 2026

---

## Task 1: TCP Socket Communication (C)

### Compilation & Execution

![Socket exchange](screenshots/task1_socket_exchange.png)

### Answers

1. **Role of `bind()` / Why client doesn't call it:**
   > `bind()` tells the OS to reserve the server address and port. The client does not normally call `bind()` because `connect()` automatically assigns an available local address and source port.

2. **What `accept()` returns:**
   > `accept()` returns a new connected socket descriptor for the client. The original server socket continues listening for future connections.

3. **Starting client before server:**
   > If the client starts before the server is listening, `connect()` will fail because no process is accepting connections on port 8080.

4. **What `htons()` does:**
   > `htons(PORT)` converts the port number from host byte order to network byte order. This is necessary because network protocols use a standardized byte order.

5. **Socket call sequence diagram:**
   > Server: `socket -> bind -> listen -> accept -> read -> send -> close`
   >
   > Client: `socket -> connect -> send -> read -> close`

---

## Task 2: POSIX Threads (C)

### Output — Without Mutex (Race Condition)

![Threads output](screenshots/task2_threads_output.png)

### Output — With Mutex (Correct)

![Threads output](screenshots/task2_threads_output.png)

### Answers

1. **What is a race condition?**
   > A race condition happens when threads access and modify shared data without synchronization. In this run, four threads changed `shared_counter` concurrently, producing `320980` instead of `400000`.

2. **What does `pthread_mutex_lock()` do?**
   > `pthread_mutex_lock()` gives a thread exclusive access to the protected section after waiting for the mutex to become available. `pthread_mutex_unlock()` releases it. The mutex run produced the correct value `400000`.

3. **Removing `pthread_join()`:**
   > Removing `pthread_join()` could let `main()` finish before worker threads complete. The program might exit and terminate the workers before they finish or before their output is reliable.

4. **Thread vs Process:**
   > A process has its own virtual address space and resources. Threads belong to a process and share its code, heap, open files, and data, but each thread has its own stack and execution state.

---

## Task 3: Java Multithreading

### ThreadDemo Output

![Java threading](screenshots/task3_java_output.png)

### RunnableDemo Output

![Java threading](screenshots/task3_java_output.png)

### PoolDemo Output

![Java threading](screenshots/task3_java_output.png)

### Answers

1. **Thread vs Runnable:**
   > Extending `Thread` makes a class itself a thread, while implementing `Runnable` separates the task from the thread that runs it. `Runnable` is more flexible and reusable because it can also be submitted to an executor or thread pool.

2. **Pool size limiting concurrency:**
   > `PoolDemo` used 2 worker threads for 6 tasks, so at most 2 tasks ran concurrently. Other tasks waited in the executor queue until a worker became available.

3. **thread.join() in Java:**
   > `join()` makes the caller wait until a Java thread terminates. It ensures `main()` does not finish or report completion before the worker threads are done.

4. **ExecutorService advantages:**
   > `ExecutorService` reuses worker threads, manages task queues, limits concurrency, and supports controlled shutdown. It is easier and more efficient than creating a new thread for every task.

---

## Task 4: Observing Threads

### Linux — `ps -eLf` Output

```text
PID: 485
Thread IDs: 485, 487, 488, 489, 490

    PID    SPID TTY          TIME CMD
    485     485 pts/0    00:00:00 threads_observe
    485     487 pts/0    00:00:00 threads_observe
    485     488 pts/0    00:00:00 threads_observe
    485     489 pts/0    00:00:00 threads_observe
    485     490 pts/0    00:00:00 threads_observe

    PID     LWP NLWP PSR STAT COMMAND
    485     485    5   8 Sl+  threads_observe
    485     487    5  12 Sl+  threads_observe
    485     488    5   9 Sl+  threads_observe
    485     489    5   9 Sl+  threads_observe
    485     490    5   9 Sl+  threads_observe
```

### Linux — htop Thread View

![htop threads](screenshots/task4_htop_threads.png)

### Linux — htop Kernel Threads (tree view, `kthreadd`)

![htop kernel threads](screenshots/task4_htop_kernel_threads.png)

### Linux — Kernel Threads (commands)

![kernel threads](screenshots/task4_kernel_threads.png)

```text
--- /proc/485/task/ ---
485
487
488
489
490

--- ps -L -o pid,lwp,nlwp,psr,stat,comm -p 485 ---
    PID     LWP NLWP PSR STAT COMMAND
    485     485    5   8 Sl+  threads_observe
    485     487    5  12 Sl+  threads_observe
    485     488    5   9 Sl+  threads_observe
    485     489    5   9 Sl+  threads_observe
    485     490    5   9 Sl+  threads_observe

--- ps --ppid 2 -o pid,ppid,psr,comm ---
    PID    PPID PSR COMMAND
      3       2   3 init-watcher
      9       2  10 init
    369       2  12 SessionLeader
    372       2   7 login
```

### Windows — Task Manager

![Task Manager threads](screenshots/task4_taskmanager_threads.png)

### Answers

1. **LWP column meaning:**
   > LWP means lightweight process ID. Linux uses it as the kernel-visible thread ID, so PID 485 has LWPs `485`, `487`, `488`, `489`, and `490`.

2. **/proc/PID/task/ count:**
   > `/proc/485/task/` contained five entries. This matches one main thread and four worker threads.

3. **Extra Java threads:**
   > The JVM creates extra threads for garbage collection, compilation, signaling, and internal runtime operations. Java processes may therefore have more threads than the application explicitly created.

4. **Linux vs Windows thread viewing:**
   > Linux exposes thread IDs and counts through `ps -L`, `/proc`, and htop. Windows Task Manager provides a simpler visual process and thread count through its Processes or Details view.

5. **kthreadd and three kernel threads:**
   > `kthreadd` is the kernel thread daemon with PID 2. Kernel threads and kernel helper processes appear in the process hierarchy and perform kernel work for the system rather than belonging to user applications.

6. **TID equal to PID, NLWP and cores:**
   > The main thread TID equals process PID `485`. `NLWP` is `5`, and the observed LWPs were running on processors `8`, `12`, `9`, `9`, and `9`.

7. **`H` and `K` in htop:**
   > In htop, `H` toggles user-space thread visibility and `K` toggles kernel thread visibility. They help distinguish application threads from kernel threads.

---

## Reflection

Socket communication demonstrated the complete server/client sequence, while thread observation showed that one process can contain several kernel-visible threads. Understanding thread sharing and synchronization helps prevent races, makes proper joining and shutdown easier, and encourages sensible concurrency limits.