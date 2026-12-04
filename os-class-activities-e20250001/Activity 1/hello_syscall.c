/* hello_syscall.c */
#include <unistd.h>
#include <string.h>

int main() {
    const char *message = "Hello, System Call!\n";
    write(1, message, strlen(message));  // fd 1 = stdout
    return 0;
}