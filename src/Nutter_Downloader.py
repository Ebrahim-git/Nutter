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


from pathlib import Path
from urllib.parse import unquote, urlsplit
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import WebKit2, Gio, GLib, Gtk


class NutterDownloader:
	def __init__(self: NutterDownloader, browser) -> None:
		self.browser = browser
		self.download_dir = Path.home() / "Downloads"
		self.download_dir.mkdir(parents=True, exist_ok=True)

		self.active_downloads = {}
		self.download_bytes = {}

		self.download_items = {}
		self.menu = Gtk.Menu()
		
		self.empty_menu = Gtk.MenuItem(label="No Active Downloads...")
		self.empty_menu.set_sensitive(False)
		
		self.menu.append(self.empty_menu)
		self.menu.show_all()

	def create_button(self: NutterDownloader) -> Gtk.MenuButton:
			button = Gtk.MenuButton()
			
			IMAGE = Gtk.Image.new_from_icon_name(
					"folder-download-symbolic",
					Gtk.IconSize.BUTTON
			)
			
			button.set_image(IMAGE)
			button.set_tooltip_text("Downloads")
			button.set_popup(self.menu)

			return button
			
	def add_download_item(self: NutterDownloader, download, filename: str) -> None:
			self.menu.remove(self.empty_menu)
			
			
			item = Gtk.MenuItem()
			item.set_tooltip_text("Click to Cancel Download")
			item.connect(
					"activate",
					lambda widget: self.cancel_download(download)
					
			)
			
			box = Gtk.Box(
					orientation=Gtk.Orientation.VERTICAL,
					spacing=4
			)
			
			header = Gtk.Box(
					orientation=Gtk.Orientation.HORIZONTAL,
					spacing=10
			)
			
			name_text = Gtk.Label(label=filename)
			name_text.set_ellipsize(3)
			name_text.set_xalign(0)
			
			percent_text = Gtk.Label(label="0%")
			
			progress = Gtk.ProgressBar()
			progress.set_fraction(0.0)
			
			header.pack_start(name_text, True, True, 0)
			header.pack_end(percent_text, False, False, 0)
			
			
			
			box.pack_start(header, False, False, 0)
			box.pack_start(progress, False, False, 0)

			item.add(box)
			self.menu.append(item)
			
			self.download_items[download] = {
					"item": item,
					"label": name_text,
					"percent": percent_text,
					"progress": progress
			}
			
			item.show_all()
			
			
	def cancel_download(self: NutterDownloader, download) -> None:
			if download not in self.download_items:
					return None

			print("[Nutter] Cancelling download...")

			download.cancel()

	def update_download_item(self: NutterDownloader, download) -> None:
			if download not in self.download_items:
					return None
					
			widgets = self.download_items[download]
			progress = download.get_estimated_progress()
			progress = max(0.0, min(progress, 1.0))

			percentage = int(progress * 100)
			
			widgets["percent"].set_text(
					f"{percentage}%"
			)
			
			widgets["progress"].set_fraction(progress)
			
	def remove_download_item(self: NutterDownloader, download) -> None:
			widgets = self.download_items.pop(download, None)

			if widgets:
					self.menu.remove(widgets["item"])

			if not self.download_items:
					parent = self.empty_menu.get_parent()
					
					if parent is None:
							self.menu.append(self.empty_menu)
					
			self.empty_menu.show()

	def connect(self: NutterDownloader, context) -> None:
		context.connect(
			"download-started",
			self.handle_download
		)

	def handle_download(self: NutterDownloader, context, download) -> None:
		request = download.get_request()
		uri = request.get_uri() if request else ""

		filename = unquote(
			Path(urlsplit(uri).path).name
		) or "download"

		print(f"[Nutter] Download started: {filename}")

		self.add_download_item(download, filename)
		self.active_downloads[download] = filename
		self.download_bytes[download] = 0

		download.connect(
			"decide-destination",
			self.decide_destination
		)
		download.connect(
			"received-data",
			self.received_data
		)
		download.connect(
			"finished",
			self.finished
		)
		download.connect(
			"failed",
			self.failed
		)

	def decide_destination(self: NutterDownloader, download, suggested_filename: str) -> bool:
		filename = unquote(
			suggested_filename or ""
		).strip()

		if not filename:
			filename = self.active_downloads.get(
				download, "download"
			)

		filename = Path(filename).name or "download"
		destination = self.download_dir / filename

		counter = 1

		while destination.exists():
			destination = self.download_dir / (
				f"{Path(filename).stem} ({counter})"
				f"{Path(filename).suffix}"
			)
			counter += 1

		try:
			file_uri = Gio.File.new_for_path(
				str(destination)
			).get_uri()

			download.set_allow_overwrite(False)
			download.set_destination(file_uri)

			self.active_downloads[download] = str(destination)

			print(f"[Nutter] Saving to: {destination}")

			return True

		except Exception as error:
			print(f"[Nutter] Destination error: {error}")
			return False

	def received_data(self: NutterDownloader, download, data_length) -> None:
		if download not in self.download_bytes:
			return None

		self.download_bytes[download] += data_length
		self.update_download_item(download)

		received = self.download_bytes[download]
		progress = download.get_estimated_progress()

		if progress > 0:
			print(
				f"\r[Nutter] {progress * 100:.1f}% "
				f"({GLib.format_size(received)})",
				end="",
				flush=True
			)
		else:
			print(
				f"\r[Nutter] Downloaded "
				f"{GLib.format_size(received)}",
				end="",
				flush=True
			)

	def finished(self: NutterDownloader, download) -> None:
		filename = self.active_downloads.pop(
			download, "download"
		)
		self.remove_download_item(download)

		self.download_bytes.pop(download, None)

		print(f"\n[Nutter] Download completed: {filename}")


	def failed(self: NutterDownloader, download, error) -> None:
			filename = self.active_downloads.pop(
					download, "download"
			)
			self.remove_download_item(download)

			self.download_bytes.pop(download, None)

			print(f"\n[Nutter] Download failed: {filename}")
			print(f"[Nutter] Error: {error.message}")
			print(f"[Nutter] Error domain: {error.domain}")
			print(f"[Nutter] Error code: {error.code}")
