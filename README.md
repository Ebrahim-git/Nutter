# PREVIEW
<img width="1046" height="706" alt="image" src="https://github.com/user-attachments/assets/bcc4caf1-8c6e-4457-92f7-ae9b6f209e4b" />

Nutter is a Free and Open Source web browser based on Gtk3 and the Webkit2 engine

Nutter's (Future Goal) is to be modular. fast and advanced.

> [!WARNING]
> Nutter is currently INCOMPLETE SOFTWARE. you will run into:
> * Missing or incomplete features
> * Bugs
> * and various other issues
> * Janky/Sketchy implementations of existing features (they are temporary)

# Building Nutter
Nutter uses meson/ninja and nuitka in a venv to compile.
before running meson, run:
``` .//setup_venv.sh ```

* dependencies:
* ` meson (build) `
* ` ninja (build) `
* ` python3-venv (build) `
* ` python3-pip (build) `
* ` Gtk3 (build, runtime) `
* ` Nuitka (build, installed by venv script) `
* ` Webkit2GTK-4.1 (build, runtime) `
* ` python3-gi (build, runtime???) `
* ` pyGobject (build, runtime???) `
* whatever the hell debian/derivatives do with gir1-2.* packages. (build)

# python Formatter script (OPTIONAL STEP)
* my codebase is rather ass so i made this for whoever is wanting to use/read my code, understand it for contribution purposes or fork it. because i refuse to use a formatter myself.

* YOU NEED TO RUN ` ` .//setup_venv.sh ` FIRST!!!!!
> after running said script, run ` .//run_formatter.sh ` and it'll format anything in ` src/ ` using ruff.


# License
Nutter is licensed under the GNU General Public V2 license. check the LICENSE file for more details.

#  Notes
* the icon for nutter is taken from [Elysia](https://github.com/elch01/elysia-icons) as a temporary placeholder.
* I made 90% of this shit in mousepad so except some janky stuff.
* this README is incomplete aswell.
* expect development to be relatively slow. 
