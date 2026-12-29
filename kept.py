"""Leaves an app and ends it, many times: is its text there again? kept.py APP"""
import os, re, subprocess, sys, time

ID = subprocess.run(["plutil", "-extract", "CFBundleIdentifier", "raw", sys.argv[1] + "/Info.plist"], capture_output=True, text=True).stdout.strip()


def sim(*w, wait=300):
    return subprocess.run(["xcrun", "simctl", *w], capture_output=True, text=True, errors="replace", timeout=wait).stdout


phone = sim("create", "kept", "iPhone 17").strip()
sim("boot", phone)
sim("bootstatus", phone, "-b", wait=900)
time.sleep(60)
sim("install", phone, sys.argv[1])


def kept():
    """How many letters the phone has now, and 0 when there is no text."""
    text = sim("spawn", phone, "defaults", "read", ID, "bone.kept")
    found = re.search(r"flaky 1(?:\\n|\n)(x+)", text)
    return len(found[1]) if found else 0


sim("launch", phone, ID)
time.sleep(10)
sim("launch", phone, "com.apple.Preferences")
time.sleep(10)
print("first", kept(), repr(sim("spawn", phone, "defaults", "read", ID, "bone.kept"))[:200], flush=True)
sim("terminate", phone, ID)
for load in (0, 8):
    busy = [subprocess.Popen(["yes"], stdout=subprocess.DEVNULL) for _ in range(load)]
    for wait in (1, 3, 6):
        lost, begun = [], 0
        for n in range(15):
            before = kept()
            sim("terminate", phone, "com.apple.Preferences")
            sim("launch", phone, ID)
            time.sleep(5)
            sim("launch", phone, "com.apple.Preferences")
            time.sleep(wait)
            sim("terminate", phone, ID)
            after = kept()
            if after == before:
                lost.append(n)
            elif after != before + 1:
                begun += 1
                print("odd", n, before, after, flush=True)
        print("RESULT", "busy" if load else "calm", "ended after", wait, "s: not kept", len(lost), "of 15", lost, "| began anew", begun, "| load", os.getloadavg()[0], flush=True)
    for b in busy:
        b.kill()
