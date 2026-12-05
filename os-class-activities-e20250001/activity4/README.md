# Class Activity 4 — Shared File API

- **Student Name:** Am Chedthameanrith
- **Student ID:** e20250001
- **Partner Name:** Houng Phynan
- **Partner Student ID:** e20230363
- **Server Machine Owner:** Chedthameanrith
- **Server IP Address:** `127.0.0.1`

---

## Task 1: C++ Before Mutex

![C++ before mutex](screenshots/cpp_before_mutex.png)

- Expected score after 20 total client requests: **20**
- Actual score: **1**
- What happened: Both client threads read the same shared score and then wrote back an increment independently, so most increments were overwritten. The delayed read-modify-write operation made the race condition visible.

---

## Task 2: C++ After Mutex

![C++ after mutex](screenshots/cpp_after_mutex.png)

- Expected score after 20 total client requests: **20**
- Actual score: **20**
- What changed after adding mutex: `std::lock_guard<std::mutex>` serializes the complete read-modify-write operation. Each thread waits for the mutex before reading, incrementing, and writing the file.

---

## Task 3: Java Before Synchronized

![Java before synchronized](screenshots/java_before_synchronized.png)

- Expected score after 20 total client requests: **20**
- Actual score: **2**
- What happened: Java started separate threads for the clients, and each unsynchronized thread could read the same score before any other thread wrote it. The competing writes therefore lost 18 increments.

---

## Task 4: Java After Synchronized

![Java after synchronized](screenshots/java_after_synchronized.png)

- Expected score after 20 total client requests: **20**
- Actual score: **20**
- What changed after adding synchronized: The `updateScore` method is synchronized, so only one thread can execute the method on the class at a time. It therefore reads, increments, and writes the shared file atomically from the server's perspective.

---

## Questions

1. **Why should clients send requests to the server instead of writing the file directly?** The server provides a controlled access point that validates requests and serializes updates. Direct client writes would bypass coordination and allow multiple clients to modify the same file unsafely.
2. **Why does the server still have a race condition before mutex or synchronized?** It creates one thread per client. Before synchronization, threads can read the same score, calculate the same next value, and overwrite one another's writes.
3. **In the C++ fixed version, what does `std::lock_guard<std::mutex>` protect?** It protects the complete read-modify-write operation on `shared_score.txt`. The lock is held until the function exits, then released automatically.
4. **In the Java fixed version, what does `synchronized` protect?** It allows only one thread at a time to execute the synchronized static `updateScore` method, protecting the file update performed inside that method.
5. **Why is the final score expected to be 20 when Student A sends 10 requests and Student B sends 10 requests?** The initial score is `0`, and there are 20 successful requests. Therefore, 20 successful increments produce a final score of `20`.
6. **What could happen if two separate servers update the same file at the same time?** A lock or synchronized method in one server does not coordinate with another process. The servers could read the same value and overwrite increments unless cross-process file locking or a shared database/single service is used.

---

## Reflection

Both approaches protect the entire read-modify-write operation rather than only a single line of code. C++ uses an explicit `std::mutex` with RAII through `std::lock_guard`, while Java uses an implicit monitor through `synchronized`. This activity taught that shared resources must be centrally controlled and that synchronization must cover the whole operation, not only the increment itself.