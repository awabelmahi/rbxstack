"""Own one Windows process tree for the duration of an automated Studio test."""
import contextlib
import subprocess
import time

import win32api
import win32con
import win32event
import win32job
import win32process


@contextlib.contextmanager
def exclusive():
    lock = win32event.CreateMutex(None, False, r"Local\rbxstack-studio-qa")
    try:
        if win32event.WaitForSingleObject(lock, 0) not in (0, 128):
            raise RuntimeError("An automated Studio run is already active")
        try:
            yield
        finally:
            win32event.ReleaseMutex(lock)
    finally:
        lock.Close()


@contextlib.contextmanager
def session(argv):
    # Bind before resume so even startup helpers belong to this disposable job.
    with exclusive(), contextlib.ExitStack() as stack:
        job = win32job.CreateJobObject(None, "")
        stack.callback(job.Close)
        kind = win32job.JobObjectExtendedLimitInformation
        limits = win32job.QueryInformationJobObject(job, kind)
        limits["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win32job.SetInformationJobObject(job, kind, limits)
        startup = win32process.STARTUPINFO()
        startup.dwFlags = win32process.STARTF_USESHOWWINDOW
        startup.wShowWindow = win32con.SW_HIDE
        proc, thread, pid, _ = win32process.CreateProcess(
            argv[0], subprocess.list2cmdline(argv), None, None, False,
            win32process.CREATE_SUSPENDED, None, None, startup)
        stack.callback(proc.Close)
        stack.callback(thread.Close)
        try:
            win32job.AssignProcessToJobObject(job, proc)
        except BaseException:
            win32api.TerminateProcess(proc, 1)
            win32event.WaitForSingleObject(proc, 5000)
            raise
        try:
            win32process.ResumeThread(thread)
            yield proc, pid
        finally:
            info = win32job.JobObjectBasicAccountingInformation
            end = time.monotonic() + 15
            while win32job.QueryInformationJobObject(job, info)["ActiveProcesses"]:
                win32job.TerminateJobObject(job, 1)
                if time.monotonic() >= end:
                    raise RuntimeError(f"Could not confirm cleanup of QA job {pid}")
                time.sleep(0.1)
