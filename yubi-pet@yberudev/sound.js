// Sounds for the fights you ask for: sends sound names to mixer.py, which mixes them into a single audio stream while
// the fight lasts. `yubi sound` turns them on and off; the choice is an empty file that the command creates or deletes.
const Gio = imports.gi.Gio;
const GLib = imports.gi.GLib;
const Ext = imports.ui.extension, use = f => (Ext.getCurrentExtension ? Ext.getCurrentExtension().imports[f] : require(`./${f}`)).api;
const { clamp, rnd, nowMs, oops } = use('engine');

const SAME_MS = 45;           // the same sound twice in a row counts as one
const MUTE = `${GLib.get_home_dir()}/.config/yubi/fights-muted`;

class Sound {
    // m: the monitor, to know which side each sound comes from. asked: you asked for this fight (spontaneous ones are silent)
    constructor(path, m, asked) {
        this.m = m; this.pipe = null; this.last = {};
        if (!asked || GLib.file_test(MUTE, GLib.FileTest.EXISTS)) return;
        try {
            const proc = Gio.Subprocess.new(['python3', '-I', '-S', `${path}/mixer.py`], Gio.SubprocessFlags.STDIN_PIPE);
            this.pipe = proc.get_stdin_pipe();
            proc.wait_async(null, (p, r) => { this.pipe = null; try { p.wait_finish(r); } catch (e) { oops(e); } });
        } catch (e) { oops(e); }
    }

    send(line) {              // never waits: if the helper cannot keep up, sounds are lost and the fight goes on
        if (this.pipe) try { this.pipe.write_nonblocking(new TextEncoder().encode(line + '\n'), null); } catch (e) { this.pipe = null; }
    }

    // x: where on the screen it happens. tone: 1 = as in the file, 2 = an octave up and half as long; [a, b] = random
    play(name, x, vol = 1, tone = 1, delay = 0) {
        const t = nowMs(), key = name.replace('+', '');
        if (!this.pipe || t - (this.last[key] || 0) < SAME_MS) return false;
        this.last[key] = t;
        const side = clamp(((x - this.m.x) / this.m.width * 2 - 1) * 0.6, -0.6, 0.6), f = Array.isArray(tone) ? rnd(...tone) : tone;
        this.send([name, side.toFixed(2), vol.toFixed(2), clamp(f, 0.4, 2.5).toFixed(2), Math.round(delay)].join(' '));
        return true;
    }

    loop(name, x, vol, tone) { this.play('+' + name, x, vol, tone); }
    unloop(name) { this.send('-' + name); }

    end() {                   // lets whatever is playing finish
        const p = this.pipe; this.pipe = null;
        if (p) try { p.close(null); } catch (e) { oops(e); }
    }

    kill() { this.send('!'); this.end(); }      // silence, right now
}

var api = { Sound };
