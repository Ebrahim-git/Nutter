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
import unittest


def parse_arguments() -> argparse.Namespace:
	parser = argparse.ArgumentParser()
	parser.add_argument(
		"argurl", help="Opens a URL at startup", nargs="?"
	)
	parser.add_argument(
		"--private-window",
		"-P",
		action="store_true",
		help="Open a private window",
	)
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

HomePage = "https://noai.duckduckgo.com/"
SearchEngine = "https://noai.duckduckgo.com/?q="


class Nutter(Gtk.Window):
	def __init__(self, argurl=None, private=None) -> None:
		super().__init__(
			title="Nutter Browser - Private Window"
			if private
			else "Nutter Browser"
		)
		self.set_icon_name("nutter-browser")
		self.set_size_request(800, 600)
		self.set_default_size(1000, 650)

		self.PrivateMode = private

		# toolbar

		toolbar = Gtk.Box(
			orientation=Gtk.Orientation.HORIZONTAL, spacing=5
		)

		# main bar

		mainbar = Gtk.Box(
			orientation=Gtk.Orientation.VERTICAL, spacing=3
		)

		# webkit shi idk

		self.notebook = Gtk.Notebook()
		self.notebook.set_scrollable(True)
		self.notebook.connect("switch-page", self.switch_tab)
		self.webview = None

		# other gui stuff

		self.backwards = Gtk.Button()
		self.backwards.set_tooltip_text("Go Back")
		self.backwards.set_image(
			Gtk.Image.new_from_icon_name(
				"go-previous-symbolic", Gtk.IconSize.BUTTON
			)
		)
		self.backwards.connect(
			"clicked", lambda button: self.webview.go_back()
		)

		self.forwards = Gtk.Button()
		self.forwards.set_tooltip_text("Go Forward")
		ICON = Gtk.Image.new_from_icon_name(
			"go-next-symbolic", Gtk.IconSize.BUTTON
		)
		self.forwards.connect(
			"clicked", lambda buttom: self.webview.go_forward()
		)

		self.forwards.set_image(ICON)
		self.forwards.set_always_show_image(True)

		self.progbar = Gtk.ProgressBar()
		self.progbar.set_show_text(False)
		self.progbar.set_visible(False)

		self.sitebar = Gtk.Entry()
		self.sitebar.set_placeholder_text("Bust The Web..")
		self.sitebar.connect("activate", self.navigate)

		self.refresh = Gtk.Button()
		self.refresh.set_tooltip_text("Reload Page")
		self.refresh.set_image(
			Gtk.Image.new_from_icon_name(
				"view-refresh", Gtk.IconSize.BUTTON
			)
		)
		self.refresh.connect("clicked", self.site_reload)

		self.newtab = Gtk.Button()
		self.newtab.set_image(
			Gtk.Image.new_from_icon_name(
				"list-add", Gtk.IconSize.BUTTON
			)
		)
		self.newtab.set_tooltip_text("Open A New Tab")
		self.newtab.connect("clicked", self.new_tab)

		# menubar(?) & Keybinds

		accel_group = Gtk.AccelGroup()
		self.add_accel_group(accel_group)

		self.menubar = Gtk.MenuBar()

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

		newtab.connect("activate", lambda item: self.new_tab())
		quitapp.connect("activate", lambda item: self.destroy())
		closetab.connect(
			"activate",
			lambda item: self.close_tab(None, self.webview),
		)
		NewPrivWin.connect(
			"activate",
			lambda item: self.get_application().create_window(
				private=True
			),
		)
		NewWin.connect(
			"activate",
			lambda item: self.get_application().create_window(
				private=False
			),
		)

		newtab.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_t,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE,
		)

		closetab.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_w,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE,
		)

		NewPrivWin.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_p,
			Gdk.ModifierType.SHIFT_MASK
			| Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE,
		)

		NewWin.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_n,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE,
		)

		quitapp.add_accelerator(
			"activate",
			accel_group,
			Gdk.KEY_q,
			Gdk.ModifierType.CONTROL_MASK,
			Gtk.AccelFlags.VISIBLE,
		)

		edit_menu = Gtk.Menu()
		edit_item = Gtk.MenuItem(label="Edit")
		edit_item.set_submenu(edit_menu)

		Cut = Gtk.MenuItem(label="Cut")
		Copy = Gtk.MenuItem(label="Copy")
		Paste = Gtk.MenuItem(label="Paste")
		AddBookmark = Gtk.MenuItem(label="Add As Bookmark")
		Reload = Gtk.MenuItem(label="Reload Page")

		edit_menu.append(Cut)
		edit_menu.append(Copy)
		edit_menu.append(Paste)
		edit_menu.append(Gtk.SeparatorMenuItem())
		edit_menu.append(AddBookmark)
		edit_menu.append(Reload)

		Cut.connect(
			"activate",
			lambda item: self.webview.execute_editing_command(
				"Cut"
			),
		)
		Paste.connect(
			"activate",
			lambda item: self.webview.execute_editing_command(
				"Paste"
			),
		)
		Copy.connect(
			"activate",
			lambda item: self.webview.execute_editing_command(
				"Copy"
			),
		)
		AddBookmark.connect("activate", self.add_as_bookmark)
		Reload.connect(
			"activate", lambda item: self.webview.reload()
		)

		view_menu = Gtk.Menu()
		view_item = Gtk.MenuItem(label="View")
		view_item.set_submenu(view_menu)

		ZoomIn = Gtk.MenuItem(label="Zoom In")
		ZoomOut = Gtk.MenuItem(label="Zoom Out")

		view_menu.append(ZoomIn)
		view_menu.append(ZoomOut)

		ZoomIn.connect("activate", lambda item: self.zoom_in())

		ZoomOut.connect(
			"activate", lambda item: self.zoom_out()
		)

		history_menu = Gtk.Menu()
		history_item = Gtk.MenuItem(label="History")
		history_item.set_submenu(history_menu)

		history_menu.connect("show", self.refresh_history_menu)
		self.history_menu = history_menu

		help_menu = Gtk.Menu()
		help_item = Gtk.MenuItem(label="Help")
		help_item.set_submenu(help_menu)

		NutterInfo = Gtk.MenuItem(label="About Nutter")

		help_menu.append(NutterInfo)

		NutterInfo.connect(
			"activate", lambda item: NutAbout(self).show()
		)

		for item in (
			file_item,
			edit_item,
			view_item,
			history_item,
			help_item,
		):
			self.menubar.append(item)

		# USER DATA SAVING/MANAGEMENT???
		self.PROFILE = Path.home() / ".NUTTER/profiles/default"
		self.DATA = self.PROFILE / "data"
		self.CACHE = self.PROFILE / "cache"
		self.HISTORY = self.PROFILE / "history.txt"

		self.PROFILE.mkdir(
			mode=0o700, parents=True, exist_ok=True
		)
		self.PROFILE.chmod(0o700)

		self.DATA.mkdir(parents=True, exist_ok=True)
		self.CACHE.mkdir(parents=True, exist_ok=True)

		if self.PrivateMode:
			self.context = WebKit2.WebContext.new_ephemeral()
		else:
			data_manager = WebKit2.WebsiteDataManager(
				base_data_directory=str(self.DATA / "SITE_DAT"),
				base_cache_directory=str(self.CACHE),
			)

			self.context = WebKit2.WebContext(
				website_data_manager=data_manager
			)

			cookie_manager = data_manager.get_cookie_manager()

			cookie_manager.set_persistent_storage(
				str(self.DATA / "cookies.sqlite"),
				WebKit2.CookiePersistentStorage.SQLITE,
			)

		self.data = BrowserData(
			self.PROFILE / "browser.db", self.PrivateMode
		)

		# ----- DOWNLOAD MANAGER -----

		self.downloader = NutterDownloader(self)

		self.downloader.connect(self.context)

		self.download_button = self.downloader.create_button()

		# toolbar & mainbar pack stuff

		self.create_bookmarks_bar()

		toolbar.pack_start(self.newtab, False, False, 0)
		toolbar.pack_start(
			self.download_button, False, False, 0
		)
		toolbar.pack_start(self.sitebar, True, True, 0)
		toolbar.pack_start(self.backwards, False, False, 0)
		toolbar.pack_start(self.refresh, False, False, 1)
		toolbar.pack_start(self.forwards, False, False, 0)

		mainbar.pack_start(self.menubar, False, False, 0)
		mainbar.pack_start(toolbar, False, False, 0)
		mainbar.pack_start(self.bookmarks_bar, False, False, 0)
		mainbar.pack_start(self.progbar, False, True, 0)
		mainbar.pack_start(self.notebook, True, True, 0)

		self.add(mainbar)
		self.new_tab(uri=argurl or HomePage)

	# this defines some search stuff

	def new_tab(
		self,
		button=None,
		uri: str = HomePage,
	) -> None:
		webview = WebKit2.WebView(web_context=self.context)
		webview.connect(
			"notify::estimated-load-progress", self.update_prog
		)
		webview.connect("notify::is-loading", self.loaded_site)
		webview.connect("notify::uri", self.update_address)
		webview.connect("notify::title", self.update_tab_title)
		webview.connect("load-changed", self.on_load_changed)
		webview.connect("decide-policy", self.on_decide_policy)

		tabbar = Gtk.Box(
			orientation=Gtk.Orientation.HORIZONTAL, spacing=0
		)
		title = Gtk.Label(label="New tab")
		title.set_width_chars(-1)
		title.set_width_chars(25)
		title.set_ellipsize(Pango.EllipsizeMode.END)
		close = Gtk.Button()
		close.set_image(
			Gtk.Image.new_from_icon_name(
				"application-exit", Gtk.IconSize.BUTTON
			)
		)
		close.set_tooltip_text("Close Tab")
		close.set_relief(Gtk.ReliefStyle.NONE)
		close.set_focus_on_click(False)
		close.connect("clicked", self.close_tab, webview)
		tabbar.pack_start(title, True, True, 0)
		tabbar.pack_start(close, False, False, 0)
		tabbar.show_all()

		page = self.notebook.append_page(webview, tabbar)
		self.notebook.set_tab_reorderable(webview, True)
		self.notebook.set_current_page(page)
		webview.show()
		webview.load_uri(uri)

	def close_tab(self, button, webview) -> None:
		page = self.notebook.page_num(webview)
		if page != -1:
			self.notebook.remove_page(page)
		if self.notebook.get_n_pages() == 0:
			self.destroy()

	def current_view(self) -> None:
		page = self.notebook.get_current_page()
		if page < 0:
			return None
		return self.notebook.get_nth_page(page)

	def switch_tab(self, notebook, page, page_num) -> None:
		self.webview = page
		uri = page.get_uri()
		self.sitebar.set_text(uri or "")
		self.progbar.set_fraction(
			page.get_estimated_load_progress()
		)
		self.progbar.set_visible(page.is_loading())

	def update_tab_title(self, webview, param) -> None:
		tabbar = self.notebook.get_tab_label(webview)
		if tabbar:
			title = tabbar.get_children()[0]
			title.set_text(webview.get_title() or "New tab")

	def update_prog(self, webview, param) -> None:
		if webview == self.current_view():
			self.progbar.set_fraction(
				webview.get_estimated_load_progress()
			)

	def loaded_site(self, webview, param) -> None:
		if webview == self.current_view():
			self.progbar.set_visible(webview.is_loading())

	@staticmethod
	def resolve_address(search: str) -> str | None:
		if not search:
			return None

		if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", search):
			return search

		if search.startswith(("about:", "file:", "data:")):
			return search

		if any(char.isspace() for char in search):
			return SearchEngine + quote_plus(search)

		candidate = (
			search.split("/")[0].split("?")[0].split("#")[0]
		)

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

		return SearchEngine + quote_plus(search)

	def zoom_in(self):
		webview = self.current_view()
		webview.set_zoom_level(
			min(3.0, webview.get_zoom_level() + 0.1)
		)

	def zoom_out(self):
		webview = self.current_view()
		webview.set_zoom_level(
			max(0.3, webview.get_zoom_level() - 0.1)
		)

	def navigate(self, entry) -> None:
		uri = self.resolve_address(entry.get_text().strip())
		if uri:
			self.webview.load_uri(uri)

	def load_history(self, item, domain) -> None:
		self.current_view().load_uri("https://" + domain)

	def add_history(self, url) -> None:
		if self.PrivateMode:
			return None

		domain = urlsplit(url).hostname

		if not domain:
			return

		domain = domain.lower()

		if domain.startswith("www."):
			domain = domain[4:]

		try:
			with open(
				self.HISTORY, "r", encoding="utf-8"
			) as file:
				history = file.read().splitlines()
		except FileNotFoundError:
			history = []

		history = [domain] + [
			item for item in history if item != domain
		]

		with open(self.HISTORY, "w", encoding="utf-8") as file:
			file.write("\n".join(history[:13]))

	def refresh_history_menu(self, menu) -> None:
		for item in menu.get_children():
			menu.remove(item)
			item.destroy()

		try:
			with open(
				self.HISTORY, "r", encoding="utf-8"
			) as file:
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
				item.connect("activate", self.load_history, domain)
				menu.append(item)

		menu.append(Gtk.SeparatorMenuItem())

		clear = Gtk.MenuItem(label="Clear History")
		clear.connect("activate", self.clear_history)
		menu.append(clear)

		menu.show_all()

	def update_address(self, webview, param) -> None:
		if webview == self.current_view():
			uri = webview.get_uri()

			if uri:
				# handle non-web URIs
				if ":" in uri and not uri.startswith(
					(
						"http:",
						"https:",
						"file:",
						"about:",
						"blob:",
						"data:",
					)
				):
					webbrowser.open(uri)

				self.sitebar.set_text(uri)

	def on_load_changed(self, webview, event) -> None:
		if event == WebKit2.LoadEvent.FINISHED:
			url = webview.get_uri()

			if url and url.startswith(("https://", "http://")):
				if not self.PrivateMode:
					self.add_history(url)

	def clear_history(self, item) -> None:
		with open(self.HISTORY, "w", encoding="utf-8") as file:
			file.write("")

		self.refresh_history_menu(self.history_menu)

	@staticmethod
	def on_decide_policy(
		webview, decision, decision_type
	) -> bool | None:
		if decision_type == WebKit2.PolicyDecisionType.RESPONSE:
			if not decision.is_mime_type_supported():
				decision.download()
				return True

			return False

	def site_reload(self, refresh) -> None:
		webview = self.current_view()
		if webview:
			webview.reload()
		print("[Nutter] Refreshing Current Page...")

	# this part is used for managing bookmarks.
	def create_bookmarks_bar(self):
		self.bookmarks_bar = Gtk.Box(
			orientation=Gtk.Orientation.HORIZONTAL, spacing=4
		)
		self.refresh_bookmarks_bar()

	def refresh_bookmarks_bar(self):
		for child in self.bookmarks_bar.get_children():
			self.bookmarks_bar.remove(child)

		for (
			bookmarks_id,
			url,
			title,
			folder,
		) in self.data.get_bookmarks():
			button = Gtk.Button()
			button.set_relief(Gtk.ReliefStyle.NONE)
			button.set_tooltip_text(url)

			button.connect("clicked", self.open_bookmark, url)
			button.connect(
				"button-press-event",
				self.bookmark_context_menu,
				bookmarks_id,
			)

			label = Gtk.Label(label=title or url)
			label.set_xalign(0.0)
			label.set_width_chars(-1)
			label.set_max_width_chars(20)
			label.set_ellipsize(Pango.EllipsizeMode.END)

			icon = Gtk.Image.new_from_icon_name(
				"send-to-symbolic", Gtk.IconSize.MENU
			)

			box = Gtk.Box(
				orientation=Gtk.Orientation.HORIZONTAL, spacing=5
			)

			box.pack_start(icon, False, False, 0)
			box.pack_start(label, False, False, 0)

			button.add(box)

			self.bookmarks_bar.pack_start(button, False, False, 0)

		self.bookmarks_bar.show_all()

	def open_bookmark(self, button, url):
		self.new_tab(uri=url)

	def bookmark_context_menu(
		self, button, event, bookmark_id
	):
		if event.button == 3:
			menu = Gtk.Menu()

			delete = Gtk.MenuItem(label="Delete Bookmark")
			rename = Gtk.MenuItem(label="Change Label")

			delete.connect(
				"activate", self.delete_bookmark, bookmark_id
			)

			rename.connect(
				"activate", self.rename_bookmark, bookmark_id
			)

			menu.append(rename)
			menu.append(delete)
			menu.show_all()
			menu.popup_at_pointer(event)

			return True

		return False

	def delete_bookmark(self, item, bookmark_id):
		self.data.remove_bookmark(bookmark_id)
		self.refresh_bookmarks_bar()

	def rename_bookmark(self, item, bookmark_id):
		dialog = Gtk.Dialog(
			title="Change Bookmark Label",
			transient_for=self,
			modal=True,
		)

		dialog.add_buttons(
			"Cancel",
			Gtk.ResponseType.CANCEL,
			"Save",
			Gtk.ResponseType.ACCEPT,
		)

		entry = Gtk.Entry()
		dialog.get_content_area().pack_start(
			entry, True, True, 8
		)

		dialog.show_all()

		if dialog.run() == Gtk.ResponseType.ACCEPT:
			title = entry.get_text().strip()

			if title:
				self.data.change_bookmark_label(bookmark_id, title)
				self.refresh_bookmarks_bar()

		dialog.destroy()

	def add_as_bookmark(self, item):
		webview = self.current_view()

		url = webview.get_uri()
		title = webview.get_title()

		if url:
			self.data.add_bookmark(url, title)
			self.refresh_bookmarks_bar()


# NutterApp CLASS
class NutterApp(Gtk.Application):
	def __init__(self) -> None:
		super().__init__(
			application_id="io.github.ebrahim.NutterBrowser",
			flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE,
		)
		self.window = None

	def do_activate(self) -> None:
		if self.window is None:
			self.window = Nutter()
			self.add_window(self.window)

		self.window.show_all()
		self.window.present()

	def do_command_line(self, command_line) -> int:
		args = command_line.get_arguments()

		self.do_activate()

		if len(args) > 1:
			url = args[1]
			self.window.current_view().load_uri(url)

		return 0

	def do_command_line(self, command_line) -> int:
		args = command_line.get_arguments()

		parser = argparse.ArgumentParser()
		parser.add_argument("argurl", nargs="?")
		parser.add_argument(
			"-P", "--private-window", action="store_true"
		)

		parsed = parser.parse_args(args[1:])

		if parsed.private_window:
			window = self.create_window(private=True)
		else:
			self.do_activate()
			window = self.window

		if parsed.argurl:
			window.current_view().load_uri(parsed.argurl)

		return 0

	def create_window(self, private: bool = False) -> Nutter:
		window = Nutter(private=private)
		self.add_window(window)
		window.show_all()
		window.present()
		return window


class SearchTests(unittest.TestCase):
	def test_exact_uri(self):
		for i in (
			"https://example.com/",
			"http://example.net/",
			"a://example.org/",
		):
			self.assertEqual(Nutter.resolve_address(i), i)

	def test_url_escaping(self):
		if "+" in Nutter.resolve_address("+"):
			self.fail()


def main() -> None:
	print("Welcome to Nutter!")
	app = NutterApp()
	app.run(sys.argv)


if __name__ == "__main__":
	main()
