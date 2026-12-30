"""Runs every lab app on the emulator, uses it like a person would, and takes screenshots."""
import os
import re
import subprocess
import time


def adb(*args):
    return subprocess.run(["adb", *args], capture_output=True).stdout


def sh(command):
    return adb("shell", command).decode(errors="replace")


def find(name):
    """Returns the centre of the view with this ID, text or description."""
    for _ in range(6):
        sh("rm -f /sdcard/ui.xml; uiautomator dump /sdcard/ui.xml")
        xml = sh("cat /sdcard/ui.xml")
        for node in re.findall(r"<node [^>]*>", xml):
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', node))
            names = (a["text"], a["content-desc"], a["resource-id"].split("/")[-1])
            if name.lower() in [n.strip().lower() for n in names]:
                x1, y1, x2, y2 = map(int, re.findall(r"\d+", a["bounds"]))
                return (x1 + x2) // 2, (y1 + y2) // 2
        time.sleep(1)
    adb_shot("error")
    raise SystemExit(f"Not on the screen: {name}\n{xml}")


def tap(name):
    x, y = find(name)
    sh(f"input tap {x} {y}")


def type_text(text):
    sh("input text '" + text.replace(" ", "%s") + "'")


def hide_keyboard():
    if "mInputShown=true" in sh("dumpsys input_method"):
        sh("input keyevent 4")
        time.sleep(1)


def adb_shot(name):
    os.makedirs("screenshots", exist_ok=True)
    with open(f"screenshots/{name}.png", "wb") as f:
        f.write(adb("exec-out", "screencap", "-p"))


def shot(name, wait=1.0):
    time.sleep(wait)
    adb_shot(name)


def start(module, package):
    print("Running", module, flush=True)
    print(adb("install", f"{module}/build/outputs/apk/debug/{module}-debug.apk").decode())
    sh(f"am start -W -n {package}/.MainActivity")
    time.sleep(6)


BASE = "com.example.android."
sh("settings put secure show_ime_with_hard_keyboard 1")
time.sleep(10)

start("lab03", BASE + "inputcontrols")
tap("name_text")
type_text("Mohammed")
shot("lab03_1_name", 3)
hide_keyboard()
tap("address_text")
type_text("Building 5")
sh("input keyevent 66")
type_text("Main Street")
shot("lab03_2_address", 2)
hide_keyboard()
tap("phone_text")
type_text("5551212")
shot("lab03_3_phone", 2)
hide_keyboard()
tap("note_text")
type_text("This is a note that takes more than one line.")
shot("lab03_4_note", 2)
hide_keyboard()
tap("label_spinner")
shot("lab03_5_spinner")
tap("Work")
shot("lab03_6_choice", 0.7)
find("Work")

start("lab04alert", BASE + "alerttest")
shot("lab04_1_alert_button")
tap("button1")
shot("lab04_2_dialog")
tap("OK")
shot("lab04_3_ok", 0.7)
time.sleep(3)
tap("button1")
time.sleep(1)
tap("Cancel")
shot("lab04_4_cancel", 0.7)
time.sleep(3)

start("lab04cafe", BASE + "droidcafe")
shot("lab04_5_cafe")
tap("ice_cream")
shot("lab04_6_order", 0.9)
time.sleep(3)
tap("sameday")
shot("lab04_7_delivery", 0.7)
time.sleep(3)

start("lab05", BASE + "tabexperiment")
find("These are the top stories:")
shot("lab05_1_top_stories")
tap("Tech News")
time.sleep(1)
find("Tech news you can use:")
shot("lab05_2_tech_news")
sh("input swipe 900 1300 100 1300 200")
time.sleep(1)
find("Cooking tips:")
shot("lab05_3_cooking")

start("lab06", BASE + "droidcafeoptions")
shot("lab06_1_icons")
tap("More options")
shot("lab06_2_menu")
tap("Contact")
shot("lab06_3_contact", 0.7)
time.sleep(3)
tap("action_status")
shot("lab06_4_status", 0.7)
time.sleep(3)
tap("ice_cream")
time.sleep(3)
tap("action_order")
time.sleep(4)
find("You ordered an ice cream sandwich.")
shot("lab06_5_order")
sh("input keyevent 4")
sh("settings put system accelerometer_rotation 0; settings put system user_rotation 1")
time.sleep(4)
find("action_favorites")
shot("lab06_6_landscape")
print("All labs passed")
