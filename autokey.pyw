#!python3.9
import keyboard
import subprocess, os
import json
import ctypes
import win32com.client
import threading
import pystray
from PIL import Image, ImageDraw
from tkinter import Toplevel, Entry, Label, Frame, filedialog, messagebox, Tk, Button
from tkinter import Scrollbar, Canvas
from pynput import keyboard as K
from pynput.keyboard import Key
from pathlib import Path
from sticky_note import StickyNoteOverlay

DEFAULT_FONT = 'System'
DEFAULT_SIZE = 16
ENTRY_SIZE = 16
HOTKEYS = []
CTRL = {Key.ctrl_l, Key.ctrl_r, Key.ctrl}
SHIFT = {Key.shift, Key.shift_l, Key.shift_r}
ALT = {Key.alt, Key.alt_l, Key.alt_r}
NUMPADCODES = {
        "num0": 82,
        "num1": 79,
        "num2": 80,
        "num3": 81,
        "num4": 75,
        "num5": 76,
        "num6": 77,
        "num7": 71,
        "num8": 72,
        "num9": 73,
        "num/": 53,
        "num*": 55,
        "num-": 74,
        "num+": 78,
        "num.": 83,
        }
NOALIAS = "#FEE3CB"
ALIASED = "#B7D0BE"
NOALIASTEXT = "#770625"
ALIASEDTEXT = "#2D454C"
THEME1="#002D41"
THEME2="#FFF9EB"
THEME3="#FDFBED"
THEME4="#E1EBF0"
THEME5="#E1EBF0"

WIDTH = 5
HEIGHT = 2
RELIEF = "raised"
BORDER = 4

try:
    with open("hotkeys.json", "r+") as f:
        HOTKEYS = json.load(f)
except:
    HOTKEYS = None

with open("stickykeys.txt", "w"):
    pass

class keyboardAtlasUI:
    WIN_HEIGHT = 88 + 22*len(HOTKEYS or [])
    WIN_WIDTH = 600
    STATE = 'idle'
    pressed_keys = set()
    keysPressedString = ""
    num = 0
    
    def __init__(self):
        try:
            with open("aliases.txt", "r+") as f:
                self.ALIASES = f.readlines()
        except FileNotFoundError:
            self.ALIASES = []
        
        self.root = Tk()
        self.root.configure(bg=THEME3)
        self.root.title("Hotkey Panel")
        #self.root.geometry(f'{self.WIN_WIDTH}x{self.WIN_HEIGHT}')

        self.hotkeyEntries = dict()
        self.hotkeyLocations = list()
        self.hotkeyEdit = list()
        self.hotkeyDelete = list()
        self.hotkeyFrames = list()
        self.hotkeyPlus = dict()
        self.hotkeyAliasEntry = list()
        self.hotkeyAliasButton = list()
        
        self.introFrame = Frame(self.root, bg=THEME1)
        self.introFrame.pack(side="top",fill="both", expand=True)
        #Label(self.introFrame, text="Hotkey Mod", font=(DEFAULT_FONT, 20)).pack(pady=20)
        
        self.shortcutsFrame = Frame(self.root, bg=THEME1)
        self.shortcutsFrame.pack(fill="both", expand=True)

        Label(self.introFrame, text="Shortcuts:", font=(DEFAULT_FONT, 24), bg=THEME1, fg=THEME3).pack()

        self.buttonFrame = Frame(self.introFrame, bg=THEME3)
        self.buttonFrame.pack(side="top")

        self.stickyNoteButton = Button(self.buttonFrame, text="Sticky", command=self.stickyNoteCall,
                                       bg=THEME3, fg=THEME1, width=WIDTH,
                                       font=(DEFAULT_FONT, DEFAULT_SIZE), relief=RELIEF, bd=BORDER)
        self.stickyNoteButton.pack(side="left")
        
        self.addButton = Button(self.buttonFrame, text="+", command=lambda:self.addHotkey(True),
                                bg=THEME3, fg=THEME1, width=WIDTH,
                                font=(DEFAULT_FONT, DEFAULT_SIZE), relief=RELIEF, bd=BORDER)
        self.addButton.pack(side="left")

        self.hotkeyMainFrame = Frame(self.shortcutsFrame, bg=THEME3)
        self.hotkeyMainFrame.pack(fill="both", expand=True)

        self.canvas = Canvas(self.hotkeyMainFrame, highlightthickness=0, height=495, width=920, bg=THEME3)
        self.scrollbar = Scrollbar(self.hotkeyMainFrame, orient="vertical", command=self.canvas.yview, bg=THEME3)
        self.scrollableFrame = Frame(self.canvas)

        self.scrollableFrame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.window_id = self.canvas.create_window((0,0), window = self.scrollableFrame, anchor="nw")

        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.window_id, width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.scrollbar.pack(side="right",fill="y")
        self.canvas.pack(side="right",fill="both", expand=True, padx=20, pady=10)

        self.setup(HOTKEYS)
        self.root.protocol("WM_DELETE_WINDOW", self.closeAllWindows)

        self.root.withdraw()

        self.icon = pystray.Icon("tray_app", self.createTrayImage(),
                                 "Hotkey Panel",
                                 menu=pystray.Menu(
                                     pystray.MenuItem("Show", self.showWindow, default=True),
                                     pystray.MenuItem("Quit", self.quitApp),
                                     ),)
        
        threading.Thread(target=self.icon.run, daemon=True).start()
        self.stickyThread = threading.Thread(target=lambda: StickyNoteOverlay("stickykeys.txt",
                                                          "#D88DE1","#CD69D8"), daemon=True)
        self.stickyThread.start()
        
        self.root.mainloop()

    def stickyNoteCall(self):
        if self.stickyThread.is_alive():
            return
        self.stickyThread = threading.Thread(target=lambda: StickyNoteOverlay("stickykeys.txt",
                                                          "#D88DE1","#CD69D8"), daemon=True)
        self.stickyThread.start()

    def _on_mousewheel(self,event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)),"units")

    def createTrayImage(self):
        image = Image.new("RGB", (64, 64), color=(30, 144, 255))
        draw = ImageDraw.Draw(image)
        draw.rectangle((16,16,48,48), fill="white")
        return image

            
    def parseShortcutDetails(self, lnkPath):
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(lnkPath)

        return {
            "target":shortcut.Targetpath,
            "arguments": shortcut.Arguments,
            "working_dir": shortcut.WorkingDirectory,
            "icon": shortcut.IconLocation}

    def setup(self, keydict, new=True):
        if keydict == None:
            return
        for hotkey in keydict:
            key = " ".join(hotkey.keys())
            keys = key.split("+")

            f = Frame(self.scrollableFrame, bg=THEME3)
            f.pack(fill="x", expand=True)
            self.hotkeyFrames.append(f)
            self.hotkeyEntries[self.num] = list()
            self.hotkeyPlus[self.num] = list()

            
            # Outer frame: white box with dark blue outline
            
            keyFrame = Frame(f, width=280, height=35, bg=THEME3)
            keyFrame.pack(side="left", padx=(0, 10))
            keyFrame.pack_propagate(False)

            for index, k in enumerate(keys):
                e = Entry(
                    keyFrame,
                    width=5,
                    font=(DEFAULT_FONT, ENTRY_SIZE),
                    relief=RELIEF,
                    bd=BORDER,
                    readonlybackground=THEME4,
                    fg=THEME1
                    )
                e.insert(0, k.upper().strip())
                e['state'] = 'readonly'
                e.pack(side="left", pady=2)
                self.hotkeyEntries[self.num].append(e)

                if index < len(keys)-1:
                    p = Label(
                    keyFrame,
                    text="+",
                    font=(DEFAULT_FONT, DEFAULT_SIZE),
                    bg=THEME3
                    )
                    p.pack(padx=5, side="left")
                    self.hotkeyPlus[self.num].append(p)
       
            
            # Outer frame: white box with dark blue outline
            l = Entry(
                    f,
                    font=(DEFAULT_FONT, ENTRY_SIZE),
                    width=18,
                    readonlybackground=THEME5,
                    relief=RELIEF,
                    bd=BORDER
                )


            self.hotkeyLocations.append(l)
            l.pack(side='left', padx=10)

            launch_data = hotkey[key]

            # Support old hotkeys.json entries
            if isinstance(launch_data, dict):
                display_path = launch_data["target"]
            else:
                display_path = launch_data

            l.insert(0, display_path)
            l.launch_data = launch_data
            l['state'] = 'readonly'
            
            edit = Button(f, text="Edit", command=lambda i=self.num: self.editHotkey(i),
                          bg=THEME1, fg=THEME3, font=(DEFAULT_FONT, DEFAULT_SIZE), bd=BORDER)
            edit.pack(side="left",padx=5, pady=2)

            self.hotkeyEdit.append(edit)

            delete = Button(f, text="Delete", command=lambda i=self.num: self.deleteHotkey(i), bg=THEME1,
                            fg=THEME3, font=(DEFAULT_FONT, DEFAULT_SIZE), bd=BORDER)
            delete.pack(side="left")

            self.hotkeyDelete.append(delete)

            # Outer frame: dark blue outline
            aliasFrame = Frame(
            f,
            width=190,
            height=38,
            bg=THEME3,
            highlightbackground=THEME1,
            highlightthickness=2
            )
            aliasFrame.pack(side="left", padx=10)
            aliasFrame.pack_propagate(False)

            # Inner alias entry
            alias = Entry(
            aliasFrame,
            font=(DEFAULT_FONT, ENTRY_SIZE),
            width=15,
            relief="flat",
            bd=0,
            bg=THEME3,
            fg=THEME1
            )

            alias.pack(fill="both", expand=True)

            self.hotkeyAliasEntry.append(alias)
            if not self.ALIASES:
                alias.insert(0, f'Alias{self.num}')
                alias.config(bg=NOALIAS, fg=NOALIASTEXT)
                aliasFrame.config(highlightbackground=NOALIAS)
            else:
                try:
                    alias.insert(0, self.ALIASES[self.num].strip())
                    alias.config(bg=ALIASED, fg=ALIASEDTEXT)
                    aliasFrame.config(highlightbackground=ALIASED)
                except IndexError:
                    alias.insert(0, f'Alias{self.num}')
                    alias.config(bg=NOALIAS, fg=NOALIASTEXT)
                    aliasFrame.config(highlightbackground=NOALIAS)

            setAlias = Button(f, font=(DEFAULT_FONT, DEFAULT_SIZE),text="Set Alias",
                              command=lambda i=self.num: self.setAlias(i), bg=THEME1, fg=THEME3, bd=BORDER)
            setAlias.pack(side="left")

            self.hotkeyAliasButton.append(setAlias)
            self.WIN_HEIGHT = 88 + 22*len(self.hotkeyEntries)
            #self.root.geometry(f"{self.WIN_WIDTH}x{self.WIN_HEIGHT}")
            self.num += 1
            '''print(len(self.hotkeyFrames),
                  len(self.hotkeyEntries), len(self.hotkeyLocations), len(self.hotkeyDelete))'''

            mappedKeys = self.mapKeys(key, launch_data)
            self.keyboardAtlas(mappedKeys[0],mappedKeys[1],mappedKeys[2])

            with open("stickykeys.txt", "a") as File:
                try:
                    File.write(f"{key}: {self.ALIASES[self.num-1].strip()}\n")
                except IndexError:
                    File.write(f"{key}: Unknown")

    def mapKeys(self, hotkey, location):
        individualKeys = hotkey.lower().split("+")
        numpad = False
        
        if individualKeys[-1] in NUMPADCODES.keys():
            individualKeys[-1] = str(NUMPADCODES[individualKeys[-1]])
            numpad = True

        hotkey = '+'.join(individualKeys)

        return (hotkey, location, numpad)

    def parseToString(self, index):
        string=''
        for entry in self.hotkeyEntries[index]:
            string+=entry.get()
            string+="+"
        string=string.rstrip("+")
        return string
            

    def setAlias(self, index):
        aliasEntry = self.hotkeyAliasEntry[index]
        aliasEntry.config(bg=ALIASED, fg=ALIASEDTEXT)

        newAlias = aliasEntry.get().strip()

        try:
            self.ALIASES[index] = newAlias
        except IndexError:
            self.ALIASES.append(newAlias)

        # Save aliases permanently
        with open("aliases.txt", "w") as File:
            for alias in self.ALIASES:
                File.write(alias.strip() + "\n")

        # Update stickykeys.txt
        with open("stickykeys.txt", "w") as File:
            for i in self.hotkeyEntries:
                key = self.parseToString(i)

                try:
                    alias = self.ALIASES[i].strip()
                except IndexError:
                    alias = "Unknown"

                File.write(f"{key}: {alias}\n")

    def addHotkey(self, new, edit=0):
        if self.STATE != 'idle':
            return
        else:
            self.STATE = 'active'
            
        if new:
            self.l = Label(self.shortcutsFrame, text="Listening...", font=(DEFAULT_FONT, DEFAULT_SIZE), bg=THEME3)
            self.l.pack()
            self.keysPressedString = ""
        else:
            self.keysPressedString = self.parseToString(edit)
            

        self.keyBinder = Toplevel(self.root)
        self.keyBinder.focus()
        self.keyBinder.geometry("400x110")
        self.keyBinder.bind("<Return>", lambda event: self.saveHotkey(new, edit))
        
        Label(self.keyBinder, text="Enter hotkey", font=(DEFAULT_FONT, DEFAULT_SIZE+5)).pack()
        self.keyPressed = Label(self.keyBinder, text="", font=(DEFAULT_FONT, DEFAULT_SIZE+10, "bold"))
        self.keyPressed.pack()
        self.keyPressed['text'] = self.keysPressedString

        self.saveHotkeyButton = Button(self.keyBinder, text="Save Hotkey",
                                       command=lambda:self.saveHotkey(new, edit))
        self.saveHotkeyButton.pack()

        self.keyboardListener = K.Listener(on_press=self.on_press, on_release=self.on_release)
        self.keyboardListener.start()

        self.keyBinder.protocol("WM_DELETE_WINDOW", self.reset)

        self.keyBinder.mainloop()
        

    def reset(self):
        try:
            self.l.destroy()
        except:
            pass
        #self.root.geometry(f'{self.WIN_WIDTH}x{self.WIN_HEIGHT}')
        self.keyBinder.destroy()
        self.keysPressedString = ''
        self.STATE = 'idle'
        self.keyboardListener.stop()

    def saveHotkey(self, new, edit=0):
        location = None
        if new and not self.keysPressedString or self.keysPressedString.endswith("+ "):
            return

        if new==False:
            try:
                L = Path(self.hotkeyLocations[edit].get()).resolve()
                if L.is_file():
                    location = L
                else:
                    location = None
            except:
                location = None

        self.keyboardListener.stop()
        file_path = filedialog.askopenfilename(initialdir=location,
            title = "Select a File to Map Hotkey",
            filetypes=(("Shortcuts", "*.lnk"),
                        ("Applications", "*.exe"),
                       ("All files", "*.*")))
        
        
        if file_path:
            file_path = str(Path(file_path))

            if file_path.endswith(".lnk"):
                details = self.parseShortcutDetails(file_path)

                launch_data = {
                    "target": str(Path(details["target"]).resolve()),
                    "arguments": details["arguments"],
                    "working_dir": details["working_dir"]
                }
            else:
                launch_data = {
                    "target": file_path,
                    "arguments": "",
                    "working_dir": str(Path(file_path).parent)
                }

                
            hotkey = [{self.keysPressedString: launch_data}]
        else:
            if new:
                self.keyBinder.lift()
                self.keyBinder.focus()
            return

        self.keyBinder.destroy()
        self.keyBinder.destroy()

        if not new:
            self.replaceHotkey(edit, hotkey[0])
        else:
            self.setup(hotkey)

        self.STATE = 'idle'
        self.keysPressedString = ''

        if new:
            self.l.destroy()

    def replaceHotkey(self, index, newHotkey):

        hotkeys = []

    # Collect all existing hotkeys
        for i in range(len(self.hotkeyEntries)):
            key = self.parseToString(i)
            location = self.hotkeyLocations[i].launch_data
            hotkeys.append({key: location})

    # Replace the old hotkey at the same position
        hotkeys[index] = newHotkey

    # Remove all old keyboard registrations
        keyboard.clear_all_hotkeys()

    # Destroy old UI frames
        for frame in self.hotkeyFrames:
            frame.destroy()

    # Reset UI collections
        self.hotkeyEntries.clear()
        self.hotkeyPlus.clear()
        self.hotkeyLocations.clear()
        self.hotkeyDelete.clear()
        self.hotkeyEdit.clear()
        self.hotkeyFrames.clear()
        self.hotkeyAliasEntry.clear()
        self.hotkeyAliasButton.clear()

        self.num = 0

    # Clear sticky keys file
        with open("stickykeys.txt", "w"):
            pass

    # Rebuild the UI with the updated hotkeys
        self.setup(hotkeys)

    # Save the updated hotkeys
        self.saveToFile(hotkeys)

    def is_pressed(self, *keys):
        return all(key in self.pressed_keys for key in keys)
    
    def has_modifier(self, modifier):
        return bool(self.pressed_keys & modifier)

    def on_press(self, key):
        self.keysPressedString = ""
        self.pressed_keys.add(key)
        numpad_keys = {
            96: "NUM0",
            97: "NUM1",
            98: "NUM2",
            99: "NUM3",
            100: "NUM4",
            101: "NUM5",
            102: "NUM6",
            103: "NUM7",
            104: "NUM8",
            105: "NUM9",
            106: "NUM*",
            107: "NUM+",
            109: "NUM-",
            110: "NUM.",
            111: "NUM/"
        }

        if self.has_modifier(CTRL) and "CTRL" not in self.keysPressedString:
            self.keysPressedString+="CTRL+"
        if self.has_modifier(SHIFT) and "SHIFT" not in self.keysPressedString:
            self.keysPressedString+="SHIFT+"
        if self.has_modifier(ALT) and "ALT" not in self.keysPressedString:
            self.keysPressedString+="ALT+"

        finalKey = [fk for fk in self.pressed_keys if isinstance(fk, K.KeyCode)]

        if finalKey:
            wantedKey = finalKey[0]
            if wantedKey.vk in numpad_keys:
                self.keysPressedString+=numpad_keys[wantedKey.vk]

            elif wantedKey.vk is not None:
                char = ctypes.windll.user32.MapVirtualKeyW(wantedKey.vk, 2)
                self.keysPressedString+= chr(char).upper()

        self.root.after(0, lambda: self.keyPressed.config(
            text=self.keysPressedString))

    def on_release(self, key):
        self.pressed_keys.discard(key)
        if self.keysPressedString.endswith("+"):    
            self.keysPressedString = ""
            self.root.after(0, lambda:self.keyPressed.config(text=''))
        
    def closeAllWindows(self):
        try:
            self.keyBinder.destroy()
        except Exception:
            pass

        keyString = ''
        hotkey = []
        
        for ind, key in enumerate(self.hotkeyEntries):
            for entry in self.hotkeyEntries[key]:
                keyString += entry.get() + '+'

            keyString = keyString.rstrip('+')
            self.addToFile(hotkey, {
            keyString: self.hotkeyLocations[ind].launch_data
            })
            self.addAliases()
            keyString = ''

        if not hotkey:
            self.saveToFile([])
            self.addAliases()


        self.root.withdraw()

    def showWindow(self, icon=None, item=None):
        self.root.after(0, self._restore_ui)

    def _restore_ui(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def quitApp(self, icon=None, item=None):
        self.closeAllWindows()
        self.icon.stop()
        self.root.after(0, self.root.destroy)

    def addAliases(self):
        with open('aliases.txt', 'w') as f:
            for alias in self.ALIASES:
                f.write(alias.strip()+'\n')

    def addToFile(self, hotkey, newDict):
        hotkey.append(newDict)
        self.saveToFile(hotkey)
        
    def saveToFile(self, hotkey):
        with open("hotkeys.json", "w") as f:
            json.dump(hotkey, f, indent=4)

    def editHotkey(self, index):
        self.addHotkey(False, index)
        

    def deleteHotkey(self, index, ghost=False):
        if not ghost:
            warning = messagebox.askyesno(
                title="Delete Hotkey",
                message="Are you sure you want to delete hotkey?",
                icon=messagebox.WARNING)

            if not warning:
                return
        
        self.num = 0
        
        self.cleanup(index)
        del self.hotkeyEntries[index]
        del self.hotkeyPlus[index]

        with open("stickykeys.txt", "w"):
            pass

        oldKeys = []
        oldLocations = []
        keyString = ""
        #[{key: location}]

        for index, key in enumerate(self.hotkeyEntries.keys()):
            for entry in self.hotkeyEntries[key]:
                keyString += entry.get() + '+'
                entry.destroy()

            keyString = keyString.rstrip('+')
            oldKeys.append(keyString)
            keyString = ''

        for key in self.hotkeyPlus.keys():
            for plus in self.hotkeyPlus[key]:
                plus.destroy()

        for i, location in enumerate(self.hotkeyLocations):
            oldLocations.append(location.launch_data)
            location.destroy()
            
            self.hotkeyDelete[i].destroy()
            self.hotkeyEdit[i].destroy()

        for frame in self.hotkeyFrames:
            frame.destroy()

        hotkeys = []
        for index, key in enumerate(oldKeys):
            hotkeys.append({key : oldLocations[index]})

        self.hotkeyEntries.clear()
        self.hotkeyLocations.clear()
        self.hotkeyPlus.clear()
        self.hotkeyDelete.clear()
        self.hotkeyFrames.clear()
        self.hotkeyEdit.clear()
        self.hotkeyAliasEntry.clear()
        self.hotkeyAliasButton.clear()
        keyboard.clear_all_hotkeys()
        #self.root.geometry("600x110")

        self.setup(hotkeys)

    def cleanup(self, index):
        entries = self.hotkeyEntries[index]
        pluses = self.hotkeyPlus[index]
        for entry in entries:
            entry.destroy()
        for plus in pluses:
            plus.destroy()
            
        self.hotkeyLocations[index].destroy()
        self.hotkeyLocations.remove(self.hotkeyLocations[index])
        self.hotkeyEdit[index].destroy()
        self.hotkeyEdit.remove(self.hotkeyEdit[index])
        self.hotkeyDelete[index].destroy()
        self.hotkeyDelete.remove(self.hotkeyDelete[index])
        self.hotkeyFrames[index].destroy()
        self.hotkeyFrames.remove(self.hotkeyFrames[index])
        self.hotkeyAliasEntry[index].destroy()
        self.hotkeyAliasEntry.remove(self.hotkeyAliasEntry[index])
        self.hotkeyAliasButton[index].destroy()
        self.hotkeyAliasButton.remove(self.hotkeyAliasButton[index])

        try:
            self.ALIASES.remove(self.ALIASES[index])
        except IndexError:
            pass

    def keyboardAtlas(self, hotkey, location, isNumpad=False):
        if isNumpad:
            num=int(hotkey[-2:])
            key=hotkey[:-2].rstrip("+")

            keyboard.add_hotkey((key, num),
                                lambda f=location: self.processor(f))
        else:
            keyboard.add_hotkey(hotkey, lambda f=location: self.processor(f))
    
        
    
    
    def processor(self, file):
        try:
        # New shortcut format
            if isinstance(file, dict):
                target = file["target"]
                arguments = file.get("arguments", "")
                working_dir = file.get("working_dir") or os.path.dirname(target)

            # Backward compatibility with old hotkeys.json
            else:
                file = file.strip()

                if file.startswith('"'):
                    target, _, arguments = file[1:].partition('"')
                    arguments = arguments.strip()
                else:
                    target = file
                    arguments = ""

                working_dir = os.path.dirname(target)

            target = os.path.expandvars(target)
            working_dir = os.path.expandvars(working_dir) if working_dir else None

            # Open folders using their default Windows handler
            if os.path.isdir(target):
                os.startfile(target)
                return

            # Check whether the target is an executable
            executable_extensions = (".exe", ".com")

            if Path(target).suffix.lower() in executable_extensions:

                command = f'"{target}"'

                if arguments:
                    command += f' {arguments}'

                subprocess.Popen(
                    command,
                    cwd=working_dir or None
                )

            else:
                # Open all other file formats with their default applications
                os.startfile(target)

        except Exception as e:
            messagebox.showerror("Launch Error", str(e))


                
keyboardAtlasUI()
