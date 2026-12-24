// Yubi & Kaji – two pixel-art rabbits that live on your desktop (Cinnamon)
// Copyright (C) 2026 yberudev · GPL-3.0-or-later · https://github.com/yberudev/Yubi-Kaji---Pets
//
//   engine.js  one clock, recycled effects, drawings and scripts
//   rabbit.js  one rabbit: physics, a will of its own, powers, flight and reactions (settings at the top)
//   scenes.js  what they do together: kiss, hug, nap, carrot, dance and tag
//   fight.js   the fight: a deck of moves, energy bars, anime banners and a finishing move
//   sound.js   the sounds of the fight: tells mixer.py which ones to play, and it mixes those in sounds/ (tools/fight_sounds.py)
//   yubi.json, kaji.json (tools/sprites.py)   fx.json (tools/fx.py)   power-up.ogg (tools/power_up_sound.py)
//
// Physics: the floor is the top of the bottom panel when it is showing, or the bottom of the screen when it is
// hidden; the top of every window is a platform. The terminal is the favorite perch: Yubi flies there when you
// open one, and flights end on it. If it touches the top of the screen, they stand on its title bar.
// With you: click = pet; drag = pick up (it swings) and throw; right click = carrot; wheel = go up or
// down a form; Super+Y = hide/call both. They vanish while a window is full screen. The `pets` command
// turns them off and on again (the whole extension).
// Energy (0–100): transforming, flying and attacking use it up; at zero, the transformation ends. Landing ends it too:
// on the floor and on windows they are always in their normal form.
// Terminal: the `yubi` command, and your failed commands, commits and long commands, arrive as a local D-Bus
// signal (io.github.yberudev.Yubi.Do) sent from ~/.config/yubi/yubi.bash. What you type never leaves
// the shell, only the exit code, the duration and the kind.
// To play around in Looking Glass: Main.yubi.act('hop'|'walk'|'run'|'window'|'down'|'sleep'|'eat'|'pet'|'dance'|'sad', or one of
// the GESTURES in rabbit.js: 'wash', 'stretch', 'sit'…), Main.kaji.power(1..4),
// Main.yubi.say('text'), Main.yubiDuo.play('kiss'|'hug'|'nap'|'carrot'|'dance'|'tag'|'fight', true)
const GLib = imports.gi.GLib;
const Meta = imports.gi.Meta;
const Main = imports.ui.main;
// `use` gives what each file shares in its `api`. Cinnamon 6.8 has a new way to load files; before it there was require()
const Ext = imports.ui.extension, use = f => (Ext.getCurrentExtension ? Ext.getCurrentExtension().imports[f] : require(`./${f}`)).api;
const { Clock, Fx } = use('engine');
const { Pet } = use('rabbit');
const { Duo } = use('scenes');

const HOTKEY = '<Super>y';
let path = '', kit = null, yubi = null, kaji = null, duo = null, key = 0, keySig = 0;

const load = name => JSON.parse(new TextDecoder().decode(GLib.file_get_contents(`${path}/${name}`)[1]));

function init(meta) { path = meta.path; }

function enable() {
    if (yubi) disable();      // Cinnamon loads it twice if the list of extensions changes while it is starting
    const clock = new Clock(), fx = new Fx(clock, load('fx.json'));
    kit = { clock, fx, load, path };
    Main.uiGroup.insert_child_above(fx.world, global.window_group);
    yubi = new Pet('yubi', kit); kaji = new Pet('kaji', kit);
    duo = new Duo(yubi, kaji, kit);
    Main.yubi = yubi; Main.kaji = kaji; Main.yubiDuo = duo;
    // with Main.keybindingManager, muffin rebuilds every shortcut and the screen freezes for 0.7 s; this only asks for one key
    key = global.display.grab_accelerator(HOTKEY, Meta.KeyBindingFlags.IGNORE_AUTOREPEAT);
    keySig = global.display.connect('accelerator-activated', (d, k) => {
        if (k !== key) return;
        const show = !(yubi.wanted || kaji.wanted);
        [yubi, kaji].forEach(p => { if (p.wanted !== show) p.toggle(); });
    });
}

function disable() {
    if (keySig) { global.display.disconnect(keySig); global.display.ungrab_accelerator(key); keySig = 0; }
    if (duo) duo.destroy();
    [yubi, kaji].forEach(p => p && p.destroy());
    if (kit) { kit.fx.destroy(); kit.clock.destroy(); }
    kit = yubi = kaji = duo = null; delete Main.yubi; delete Main.kaji; delete Main.yubiDuo;
}
