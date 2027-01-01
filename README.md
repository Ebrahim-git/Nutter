# PREVIEW

<img width="1046" height="706" alt="image" src="https://github.com/user-attachments/assets/bcc4caf1-8c6e-4457-92f7-ae9b6f209e4b" />

Nutter is a Free and Open Source web browser based on Gtk3 and the Webkit2 engine

Nutter's (Future Goal) is to be modular. fast and advanced.

> [!WARNING]
> Nutter is currently INCOMPLETE SOFTWARE. you will run into:
>
> * Missing or incomplete features
> * Bugs
> * and various other issues
> * Janky/Sketchy implementations of existing features (they are temporary)

# Building Nutter

Nutter uses [uv](https://docs.astral.sh/uv/) to manage the project, and meson/ninja with Nuitka to compile it.

## Dependencies

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then install the GTK deps from your distro's repo:

* C compiler and `pkg-config`
* Python
* Cairo and GObject Introspection development files
* Gtk3
* WebKit2GTK 4.1 (with its GObject Introspection data)

Package names differ between distros. You can search for them on [pkgs.org](https://pkgs.org/), and the [PyGObject docs](https://pygobject.gnome.org/getting_started.html) list the build requirements for common ones.

Everything else is installed by uv.

## Build

```bash
uv sync             # set up the environment
uv run poe doctor   # check GTK and WebKit
uv run poe build    # binary ends up in build/nutter
```

## Install

```bash
uv run poe install
```

## Uninstall

```bash
uv run poe uninstall
```

The compiled binary doesn't need Python or uv, but it still needs Gtk3 and Webkit2GTK-4.1 on your system.

## Run from source

```bash
uv run nutter
```

# Formatter

* my codebase is rather ass so i made this for whoever is wanting to use/read my code, understand it for contribution purposes or fork it. because i refuse to use a formatter myself.

```bash
uv run poe format
```

> this formats anything in `src/` using ruff.

# License

Nutter is licensed under the GNU General Public V2 license. check the LICENSE file for more details.

# Notes

* the icon for nutter is taken from [Elysia](https://github.com/elch01/elysia-icons) as a temporary placeholder.
* I made 90% of this shit in mousepad so except some janky stuff.
* this README is incomplete aswell.
* expect development to be relatively slow.
