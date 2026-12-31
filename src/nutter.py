#!/usr/bin/env python3

# Nutter - A Lightweight web browser based on WebKit2GTK
# Copyright (C) 2026 Ebrahim-git
# https://github.com/Ebrahim-git
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see:
# https://www.gnu.org/licenses/old-licenses/gpl-2.0.html

import ipaddress
import re
import gi
import sys
import os
import sqlite3
import argparse
import webbrowser

print("Welcome to Nutter!")
def parse_arguments() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser()
	parser.add_argument("argurl", help="Opens a URL at startup", nargs="?")
	parser.add_argument("--private-window", "-P", action="store_true", help="Open a private window")
	return parser.parse_args()
	



from Nutter_Downloader import NutterDownloader
from browser_data import BrowserData
from NutterAboutDialog import NutAbout

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gtk, WebKit2, Pango, Gio, Gdk
from pathlib import Path
from urllib.parse import quote_plus, urlsplit


class Nutter(Gtk.Window):
	def __init__(nut: Nutter, argurl=None, private=None) -> None:
		super().__init__(title="Nutter Browser - Private Window" if private else "Nutter Browser")
		nut.set_icon_name("nutter-browser")
		nut.set_size_request(800, 600)
		nut.set_default_size(1000, 650)

		nut.PrivateMode = private

		# toolbar
		
		toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing= 5)
		
		# main bar
		
		mainbar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing= 3)
		
		# webkit shi idk
		
		nut.notebook = Gtk.Notebook()
		nut.notebook.set_scrollable(True)
		nut.notebook.connect("switch-page", nut.switch_tab)
		nut.webview = None
		
		# other gui stuff
		
		nut.backwards = Gtk.Button()
		nut.backwards.set_tooltip_text("Go Back")
		nut.backwards.set_image(Gtk.Image.new_from_icon_name("go-previous-symbolic", Gtk.IconSize.BUTTON))
		nut.backwards.connect("clicked", lambda button: nut.webview.go_back())

		nut.forwards = Gtk.Button()
		nut.forwards.set_tooltip_text("Go Forward")
		ICON = Gtk.Image.new_from_icon_name("go-next-symbolic", Gtk.IconSize.BUTTON)
		nut.forwards.connect("clicked", lambda buttom: nut.webview.go_forward())


		nut.forwards.set_image(ICON)
		nut.forwards.set_always_show_image(True)

		nut.progbar = Gtk.ProgressBar()
		nut.progbar.set_show_text(False)
		nut.progbar.set_visible(False)

		nut.sitebar = Gtk.Entry()
		nut.sitebar.set_placeholder_text("Bust The Web..")
		nut.sitebar.connect("activate", nut.navigate)
		
		
		nut.refresh = Gtk.Button()
		nut.refresh.set_tooltip_text("Reload Page")
		nut.refresh.set_image(Gtk.Image.new_from_icon_name("view-refresh", Gtk.IconSize.BUTTON))
		nut.refresh.connect("clicked", nut.site_reload)
		
		nut.newtab = Gtk.Button()
		nut.newtab.set_image(Gtk.Image.new_from_icon_name("list-add", Gtk.IconSize.BUTTON))
		nut.newtab.set_tooltip_text("Open A New Tab")
		nut.newtab.connect("clicked", nut.new_tab)
		

	# menubar(?) & Keybinds
	
		accel_group = Gtk.AccelGroup()
		nut.add_accel_group(accel_group)

		nut.menubar = Gtk.MenuBar()
		
		file_menu = Gtk.Menu()
		file_item = Gtk.MenuItem(label="File")
		file_item.set_submenu(file_menu)
		
		newtab = Gtk.MenuItem(label="New Tab")
		closetab = Gtk.MenuItem(label="Close Tab")
		quitapp = Gtk.MenuItem(label="Quit")
		NewPrivWin = Gtk.MenuItem(label="New Private Window")
		NewWin = Gtk.MenuItem(label="New Window")
		
		file_menu.append(newtab)
		file_menu.append(closetab)
		file_menu.append(Gtk.SeparatorMenuItem())
		file_menu.append(NewWin)
		file_menu.append(NewPrivWin)
		file_menu.append(Gtk.SeparatorMenuItem())
		file_menu.append(quitapp)
		
		newtab.connect("activate", lambda item: nut.new_tab())
		quitapp.connect("activate", lambda item: nut.destroy())
		closetab.connect("activate", lambda item: nut.close_tab(None, nut.webview))
		NewPrivWin.connect("activate", lambda item: nut.get_application().create_window(private=True))
		NewWin.connect("activate", lambda item: nut.get_application().create_window(private=False))
		
		newtab.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_t,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE
		)
		
		closetab.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_w,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE
		)
		
		NewPrivWin.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_p,
			Gdk.ModifierType.SHIFT_MASK | Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE
		)
		
		NewWin.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_n,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE
		)
		
		quitapp.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_q,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE
		)
		
		
		edit_menu = Gtk.Menu()
		edit_item = Gtk.MenuItem(label="Edit")
		edit_item.set_submenu(edit_menu)
		
		Cut = Gtk.MenuItem(label="Cut")
		Copy = Gtk.MenuItem(label="Copy")
		Paste = Gtk.MenuItem(label="Paste")
		Reload = Gtk.MenuItem(label="Reload Page")
		
		edit_menu.append(Cut)
		edit_menu.append(Copy)
		edit_menu.append(Paste)
		edit_menu.append(Gtk.SeparatorMenuItem())
		edit_menu.append(Reload)
		
		Cut.connect("activate", lambda item: nut.webview.execute_editing_command("Cut"))
		Paste.connect("activate", lambda item: nut.webview.execute_editing_command("Paste"))
		Copy.connect("activate", lambda item: nut.webview.execute_editing_command("Copy"))
		Reload.connect("activate", lambda item: nut.webview.reload())
		
		history_menu = Gtk.Menu()
		history_item = Gtk.MenuItem(label="History")
		history_item.set_sensitive(not nut.PrivateMode)
		history_item.set_submenu(history_menu)
		
		history_menu.connect("show", nut.refresh_history_menu)
		nut.history_menu = history_menu
		
		help_menu = Gtk.Menu()
		help_item = Gtk.MenuItem(label="Help")
		help_item.set_submenu(help_menu)
		
		NutterInfo = Gtk.MenuItem(label="About Nutter")
		
		help_menu.append(NutterInfo)
		
		NutterInfo.connect(
				"activate",
				lambda item: NutAbout(nut).show()
		)
		
		
		for item in (file_item, edit_item, history_item, help_item):
			nut.menubar.append(item)
		


		# USER DATA SAVING/MANAGEMENT???
		if nut.PrivateMode:
			nut.context = WebKit2.WebContext.new_ephemeral()
		else:
			nut.PROFILE = Path.home() / ".NUTTER/profiles/default"
			nut.DATA = nut.PROFILE / "data"
			nut.CACHE = nut.PROFILE / "cache"
			nut.HISTORY = nut.PROFILE / "history.txt"

			nut.PROFILE.mkdir(mode=0o700, parents=True, exist_ok=True)
			nut.PROFILE.chmod(0o700)

			nut.DATA.mkdir(parents=True, exist_ok=True)
			nut.CACHE.mkdir(parents=True, exist_ok=True)

			data_manager = WebKit2.WebsiteDataManager(
				base_data_directory=str(nut.DATA / "SITE_DAT"),
				base_cache_directory=str(nut.CACHE)
			)

			nut.context = WebKit2.WebContext(website_data_manager=data_manager)
			
			cookie_manager = data_manager.get_cookie_manager()

			cookie_manager.set_persistent_storage(
					str(nut.DATA / "cookies.sqlite"),
					WebKit2.CookiePersistentStorage.SQLITE
			)
			
			nut.data = BrowserData(
				nut.PROFILE / "browser.db"
			)




		# ----- DOWNLOAD MANAGER -----

		nut.downloader = NutterDownloader(nut)



		nut.downloader.connect(nut.context)
		
		nut.download_button = nut.downloader.create_button()

		# toolbar & mainbar pack stuff

		toolbar.pack_start(nut.newtab, False, False, 0)
		toolbar.pack_start(nut.download_button, False, False, 0)
		toolbar.pack_start(nut.sitebar, True, True, 0)
		toolbar.pack_start(nut.backwards, False, False, 0)
		toolbar.pack_start(nut.refresh, False, False, 1)
		toolbar.pack_start(nut.forwards, False, False, 0)
	
		mainbar.pack_start(nut.menubar, False, False, 0)	
		mainbar.pack_start(toolbar, False, False, 0)
		mainbar.pack_start(nut.progbar, False, True, 0)
		mainbar.pack_start(nut.notebook, True, True, 0)


		nut.add(mainbar)
		nut.new_tab(uri=argurl or "https://noai.duckduckgo.com")
		
# this defines some search stuff

	def new_tab(nut: Nutter, button=None, uri: str = "https://noai.duckduckgo.com") -> None:
		webview = WebKit2.WebView(web_context=nut.context)
		webview.connect("notify::estimated-load-progress", nut.update_prog)
		webview.connect("notify::is-loading", nut.loaded_site)
		webview.connect("notify::uri", nut.update_address)
		webview.connect("notify::title", nut.update_tab_title)
		webview.connect("load-changed", nut.on_load_changed)
		webview.connect("decide-policy", nut.on_decide_policy)
		
		tabbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
		title = Gtk.Label(label="New tab")
		title.set_width_chars(23)
		title.set_ellipsize(Pango.EllipsizeMode.END)
		close = Gtk.Button()
		close.set_image(Gtk.Image.new_from_icon_name("application-exit", Gtk.IconSize.BUTTON))
		close.set_tooltip_text("Close Tab")
		close.set_relief(Gtk.ReliefStyle.NONE)
		close.set_focus_on_click(False)
		close.connect("clicked", nut.close_tab, webview)
		tabbar.pack_start(title, True, True, 0)
		tabbar.pack_start(close, False, False, 0)
		tabbar.show_all()
		
		page = nut.notebook.append_page(webview, tabbar)
		nut.notebook.set_tab_reorderable(webview, True)
		nut.notebook.set_current_page(page)
		webview.show()
		webview.load_uri(uri)
	
	def close_tab(nut: Nutter, button, webview) -> None:
		page = nut.notebook.page_num(webview)
		if page != -1:
			nut.notebook.remove_page(page)
		if nut.notebook.get_n_pages() == 0:
			nut.destroy()
	
	def current_view(nut: Nutter) -> None:
		page = nut.notebook.get_current_page()
		if page < 0:
			return None
		return nut.notebook.get_nth_page(page)
	
	def switch_tab(nut: Nutter, notebook, page, page_num) -> None:
		nut.webview = page
		uri = page.get_uri()
		nut.sitebar.set_text(uri or "")
		nut.progbar.set_fraction(page.get_estimated_load_progress())
		nut.progbar.set_visible(page.is_loading())
	
	def update_tab_title(nut: Nutter, webview, param) -> None:
		tabbar = nut.notebook.get_tab_label(webview)
		if tabbar:
			title = tabbar.get_children()[0]
			title.set_text(webview.get_title() or "New tab")
	
	def update_prog(nut: Nutter, webview, param) -> None:
		if webview == nut.current_view():
			nut.progbar.set_fraction(webview.get_estimated_load_progress())
	
	def loaded_site(nut: Nutter, webview, param) -> None:
		if webview == nut.current_view():
			nut.progbar.set_visible(webview.is_loading())

	def resolve_address(nut: Nutter, entry) -> str|None:
		search = entry.get_text().strip()
		if not search:
			return None
			
		if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", search):
			return search
			
		if search.startswith(("about:", "file:", "data:")):
			return search

		if any(char.isspace() for char in search):
			return "https://noai.duckduckgo.com/?q=" + quote_plus(search)
		
		candidate = search.split("/")[0].split("?")[0].split("#")[0]
	
		try:
			ipaddress.ip_address(candidate.strip("[]"))
			is_address = True
		except ValueError:
			is_address = (
				candidate == "localhost"
				or "." in candidate
				or candidate.startswith("www.")
			)
			
		if is_address:
			return "https://" + search
		
		return "https://noai.duckduckgo.com/?q=" + quote_plus(search)

	def navigate(nut: Nutter, entry) -> None:
		uri = nut.resolve_address(entry)
		if uri:
				nut.webview.load_uri(uri)
				
	def load_history(nut: Nutter, item, domain) -> None:
		nut.current_view().load_uri("https://" + domain)
				
				
				
	def add_history(nut: Nutter, url) -> None:
		domain = urlsplit(url).hostname

		if not domain:
			return

		domain = domain.lower()

		if domain.startswith("www."):
			domain = domain[4:]

		try:
			with open(nut.HISTORY, "r", encoding="utf-8") as file:
				history = file.read().splitlines()
		except FileNotFoundError:
			history = []

		history = [domain] + [
			item for item in history if item != domain
		]

		with open(nut.HISTORY, "w", encoding="utf-8") as file:
			file.write("\n".join(history[:13]))


	def refresh_history_menu(nut: Nutter, menu) -> None:
		for item in menu.get_children():
			menu.remove(item)
			item.destroy()

		try:
			with open(nut.HISTORY, "r", encoding="utf-8") as file:
				history = file.read().splitlines()
		except FileNotFoundError:
			history = []

		if not history:
			empty = Gtk.MenuItem(label="No history")
			empty.set_sensitive(False)
			menu.append(empty)
		else:
			for domain in history[:13]:
				item = Gtk.MenuItem(label=domain)
				item.connect("activate", nut.load_history, domain)
				menu.append(item)
				
		menu.append(Gtk.SeparatorMenuItem())
		
		clear = Gtk.MenuItem(label="Clear History")
		clear.connect("activate", nut.clear_history)
		menu.append(clear)
		
		menu.show_all()
		
	def update_address(nut: Nutter, webview, param) -> None:
		if webview == nut.current_view():
			uri = webview.get_uri()
			
			
			if uri:
				# handle non-web URIs
				if ":" in uri and not uri.startswith(("http:", "https:", "file:", "about:", "blob:", "data:")):
					webbrowser.open(uri)

				nut.sitebar.set_text(uri)

	def on_load_changed(nut: Nutter,webview, event) -> None:
		if event == WebKit2.LoadEvent.FINISHED:
			url = webview.get_uri()
		
			if url and url.startswith(("https://", "http://")):
				if not nut.PrivateMode:
					nut.add_history(url)
				
	def clear_history(nut: Nutter,item) -> None:
		with open(nut.HISTORY, "w", encoding="utf-8") as file:
			file.write("")

		nut.refresh_history_menu(nut.history_menu)
			
	def on_decide_policy(nut: Nutter,webview, decision, decision_type) -> bool:
		if decision_type == WebKit2.PolicyDecisionType.RESPONSE:
			if not decision.is_mime_type_supported():
					decision.download()
					return True

			return False

	
	def site_reload(nut: Nutter,refresh) -> None:
		webview = nut.current_view()
		if webview:
			webview.reload()
		print("[Nutter] Refreshing Current Page...")
		
		
# NutterApp CLASS
class NutterApp(Gtk.Application):
	def __init__(app: NutterApp) -> None:
		super().__init__(
			application_id="io.github.ebrahim.NutterBrowser",
			flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE
		)
		app.window = None

	def do_activate(app: NutterApp) -> None:
		if app.window is None:
			app.window = Nutter()
			app.add_window(app.window)

		app.window.show_all()
		app.window.present()

	def do_command_line(app: NutterApp, command_line) -> int:
		args = command_line.get_arguments()

		app.do_activate()

		if len(args) > 1:
			url = args[1]
			app.window.current_view().load_uri(url)

		return 0

	def do_command_line(app: NutterApp, command_line) -> int:
		args = command_line.get_arguments()

		parser = argparse.ArgumentParser()
		parser.add_argument("argurl", nargs="?")
		parser.add_argument("-P", "--private-window", action="store_true")

		parsed = parser.parse_args(args[1:])

		if parsed.private_window:
			window = app.create_window(private=True)
		else:
			app.do_activate()
			window = app.window

		if parsed.argurl:
			window.current_view().load_uri(parsed.argurl)

		return 0

	def create_window(app: NutterApp, private: bool = False) -> Nutter:
		window = Nutter(private=private)
		app.add_window(window)
		window.show_all()
		window.present()
		return window


if __name__ == "__main__":
	app = NutterApp()
	app.run(sys.argv)
