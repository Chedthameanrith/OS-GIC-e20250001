#!/bin/bash
cd '/mnt/d/$School/Year4/OS/OS-GIC-e20250001/os-class-activities-e20250001/activity3/task2_threads/'
./threads_observe &
sleep 2
ps -eLf | grep threads_observe
echo "---"
ps -T -p $(pgrep -f threads_observe | head -1)
echo "---"
ls /proc/$(pgrep -f threads_observe | head -1)/task/
echo "---"
ps -L -o pid,lwp,nlwp,psr,stat,comm -p $(pgrep -f threads_observe | head -1)
echo "---"
ps --ppid 2 -o pid,ppid,psr,comm | head -15
echo "---"
ps -eo pid,ppid,nlwp,comm --forest | head -30