<div align="center">

<img src="docs/trailer.gif" width="800" alt="Yubi and Kaji on a Linux desktop: they hop onto a window, kiss, power up after a commit and fight">

# Yubi & Kaji

**Two pixel-art rabbits that live on your Linux desktop.**<br>
They climb your windows, keep you company in the terminal, power up, fly,<br>
fall in love, and settle everything with an anime fight.

[![License](https://img.shields.io/badge/license-GPL--3.0-834a86)](LICENSE)
[![Cinnamon](https://img.shields.io/badge/Cinnamon-5.6_or_newer-f28c28)](#install)
[![Stars](https://img.shields.io/github/stars/yberudev/Yubi-Kaji---Pets?color=4fb4f5)](https://github.com/yberudev/Yubi-Kaji---Pets/stargazers)

[Install](#install) · [What they do](#what-they-do) · [Settings](#settings) · [Commands](#commands) · [Questions](#questions) · [Support](#support)

</div>

**Yubi** is a cheerful rabbit with an orange scarf and a weakness for carrots. **Kaji** is a ninja rabbit who trains a lot, never gives up, and is hopelessly in love with her. They are an extension for the [Cinnamon](https://github.com/linuxmint/cinnamon) desktop, the one Linux Mint made famous.

## Install

On any distro with **Cinnamon 5.6 or newer**, open a terminal and run:

```bash
curl -fsSL https://raw.githubusercontent.com/yberudev/Yubi-Kaji---Pets/main/install.sh | bash
```

That is all: a few seconds later they drop onto your desktop. It installs only for your user, inside your home folder, and never asks for your password. Run the same line again to update: your settings stay as they are.

<details>
<summary>Prefer to look before you run it?</summary>

```bash
git clone https://github.com/yberudev/Yubi-Kaji---Pets.git
cd Yubi-Kaji---Pets
./install.sh
```

What it does, in full:

- copies the extension to `~/.local/share/cinnamon/extensions/` and turns it on;
- puts its translations in `~/.local/share/locale/`;
- puts three commands, `yubi`, `kaji` and `pets`, in `~/.local/bin/`;
- adds a few lines to `~/.bashrc`, so that they notice how your commands went. To skip this part, use `./install.sh --no-bashrc`.

The first time they start, they also make their own sounds, in a second or two, and keep them in `~/.cache/`.

</details>

### If you don't have Cinnamon yet

Install it, log out, choose **Cinnamon** on the login screen, and run the line above. Your current desktop stays where it is.

| Distro | Command |
|---|---|
| **Linux Mint** and **LMDE** | Nothing to do: the Cinnamon edition already has it |
| **Ubuntu** 24.04 or newer, and distros based on it | `sudo apt install cinnamon-desktop-environment` |
| **Debian** 12 or newer, and distros based on it | `sudo apt install cinnamon-desktop-environment` |
| **Fedora** | `sudo dnf install @cinnamon-desktop-environment` |
| **Arch**, **EndeavourOS**, **CachyOS**, **Manjaro** | `sudo pacman -S cinnamon` |
| **openSUSE** | `sudo zypper install -t pattern cinnamon` |
| **Void** | `sudo xbps-install -S cinnamon` |
| **Gentoo** | `sudo emerge --ask gnome-extra/cinnamon` |
| **NixOS** | `services.xserver.desktopManager.cinnamon.enable = true;` in `configuration.nix` |
| **Mageia** | `sudo dnf install task-cinnamon` |

They were installed and tried on Linux Mint 22.3, LMDE 7, Debian 12 and 13, Ubuntu 24.04 and 26.04, Fedora 43 and 44, Arch, Manjaro and Void, from Cinnamon 5.6 to 6.8, on X11 and on Wayland. openSUSE, Gentoo, NixOS and Mageia have the same Cinnamon, but nobody has tried them there yet: if you do, [say how it went](https://github.com/yberudev/Yubi-Kaji---Pets/issues).

### Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/yberudev/Yubi-Kaji---Pets/main/install.sh | bash -s -- --remove
```

It takes out everything it brought, their settings included.

## What they do

### They live on your windows

The top of every window is a platform. They hop onto it, sit on the edge with their legs hanging, comment on the programs you open, and fall when you close it. When the panel hides, they walk along the bottom of the screen.

<img src="docs/windows.gif" width="800" alt="Yubi and Kaji hop onto a file manager window, sit on its edge and fall when it closes">

### They keep you company in the terminal

A commit makes Yubi power up. A failed command makes her sad, and Kaji comes to comfort her. A long command that finishes deserves a party. And while you type, she types along.

<img src="docs/terminal.gif" width="800" alt="git commit makes Yubi transform; a failed test makes her sad and Kaji hugs her">

### They are in love

<img src="docs/love.gif" width="800" alt="They run to each other, Kaji gives her a flower, and they kiss">

### They power up

Seven forms for Yubi and four for Kaji. Transformed, they fly, do tricks and throw giant carrots and spiral orbs. All of it uses up energy: when the bar is empty, they go back to normal. Carrots and sleep fill it again.

<img src="docs/power.gif" width="800" alt="yubi power max: Yubi reaches her seventh form, flies and fires a carrot blast. Then Kaji reaches his last one and joins her">

<div align="center"><img src="docs/forms.gif" alt="All the forms of Yubi and Kaji"></div>

### They fight

Ask for it with `yubi fight`, or wait: now and then they spar on their own, in silence. Every fight is different: beam struggles, ninja clones, shuriken rain, pinball, clashes at the speed of light and a finishing move, with energy bars, anime banners and retro sounds.

<img src="docs/fight.gif" width="800" alt="yubi fight: name banners, transformations, ninja clones, a beam struggle and a giant carrot to finish">

### You can play with them

Click one to pet it, drag it to pick it up and throw it, right-click to feed it a carrot, and scroll over it to change its form.

<img src="docs/mouse.gif" width="800" alt="Petting, feeding and throwing Yubi with the mouse">

### And they have a life of their own

<div align="center"><img src="docs/gestures.gif" alt="Walking, running, waving, dancing, washing, scratching, eating a carrot, training, smelling a flower, digging, working and stretching"></div>

They also dance when music is playing, chase each other, nap together, celebrate when you plug in the charger and warn you when the battery is low. If you are away for a while, they fall asleep.

## Settings

<img src="docs/settings.gif" width="800" alt="The settings window: a switch for each rabbit, their size, their sounds and their shortcut. In the Play tab, a click on Kiss makes them kiss">

Run `pets settings`, or open **System Settings → Extensions** and click the gear next to Yubi & Kaji. Choose who lives on your desktop, how big they are, what you hear and which keys hide them. Not a terminal person? The **Play** tab has buttons to ask them for a fight, a kiss, a dance and more.

They speak **English** and **Portuguese**, following the language of your desktop. [Teach them yours](#another-language).

## Commands

`yubi` talks to Yubi and `kaji` talks to Kaji, with the same words.

| Command | What happens |
|---|---|
| `yubi hello` | says hi. Also: `carrot`, `pet`, `dance`, `wave`, `twirl`, `flower`, `wash`, `scratch`, `stretch`, `dig`, `work`, `train`, `sleep`, `look` |
| `yubi walk` | moves. Also: `run`, `jump`, `window` (hop onto one), `sit`, `down` |
| `yubi say "text"` | says whatever you want |
| `yubi power` | goes up one level. `yubi power 5` or `yubi power max` go straight there, and `yubi normal` goes back |
| `yubi fly` | also `land` and `blast`. Kaji has `orb` and `clones` |
| `yubi kiss` | together: also `hug`, `fight`, `nap`, `tag`, `duet` |
| `yubi sound` | turns the sounds of the fights on or off |
| `pets` | turns both rabbits off, or on again. `pets settings` opens their settings |

**Super+Y** hides them for a while, or calls them back. You can choose other keys in the settings.

## Good pets

- **Light.** Both rabbits and all their effects share one clock that runs only while something moves. If your computer is busy, they simplify the effects. On battery they calm down, and while you are away they sleep and use nothing.
- **Quiet.** On their own, they never make a sound. You only hear them when you ask for a fight, or when something you did makes them transform: a command, a commit, the charger. The settings have a switch for each of the two.
- **Discreet.** They vanish while a window is full screen, so they never get in the way of a video, a game or a presentation.
- **Private.** Nothing ever leaves your computer. They know *that* a key was pressed in the terminal, never *which* one, and your commands only tell them whether they worked, how long they took, and whether it was a commit or a push.

## Questions

**Do they work on GNOME, KDE, Xfce or Hyprland?** Not yet. They are made with Cinnamon's own building blocks, so they need Cinnamon. You can install it next to your current desktop and choose at login.

**The `yubi` command is not found.** Open a new terminal. If you use zsh or fish, or installed with `--no-bashrc`, add `~/.local/bin` to your `PATH`.

**Do they react to my commands in zsh or fish?** Only in bash for now. The commands themselves work in any shell.

**Something is wrong.** [Open an issue](https://github.com/yberudev/Yubi-Kaji---Pets/issues) with your distro, the output of `cinnamon --version`, and the last lines of `~/.xsession-errors`.

## Inside

Plain JavaScript that runs inside Cinnamon, with no dependencies and nothing to compile. The extension is in `yubi-pet@yberudev/`:

| File | What is in it |
|---|---|
| `extension.js` | turns them on and off, and follows the settings and the shortcut |
| `engine.js` | the clock, the recycled effects and the scripts |
| `rabbit.js` | one rabbit: physics, moods, powers and reactions |
| `scenes.js` | what they do together |
| `fight.js` | the fights: a deck of moves and a finishing move |
| `letters.js` | the pixel lettering of the bubbles and the banners |
| `sound.js`, `make_sounds.py`, `mixer.py` | the sounds: every one is synthesized from scratch on your computer, the first time |
| `yubi.json`, `kaji.json`, `fx.json` | the drawings and the effects |
| `settings-schema.json` | the settings window |
| `terminal.bash` | what your terminal tells them, and the commands for bash |
| `po/` | the translations |

`terminal/` has the commands for the other shells, and `tools/` draws every sprite and effect from scratch, in Python.

Every pixel is text. To change a rabbit, edit `tools/sprites.py` and run this (the preview needs Pillow):

```bash
python3 tools/sprites.py yubi yubi-pet@yberudev/yubi.json preview.png
```

### Another language

1. Copy `yubi-pet@yberudev/po/yubi-pet@yberudev.pot` to a new file next to it, named after your language: `es.po`, `fr.po`, `ja.po`...
2. Translate it with [Poedit](https://poedit.net) or with any text editor.
3. Run `./install.sh`, and they speak it, as long as your desktop does too.

Then open a pull request, so that everybody gets it. Ideas, new moves and bug fixes are just as welcome.

## Support

If they made you smile, **give them a star** ⭐ and show them to a friend: it is how other people find them.

## License

[GPL-3.0-or-later](LICENSE) © 2026 [yberudev](https://github.com/yberudev). The characters, drawings, lettering and sounds are original, made with love for classic anime.
