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


import gi
import random

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


class NutAbout:
  def __init__(self, parent: Gtk.Window) -> None:
    self.dialog = Gtk.AboutDialog()

    self.dialog.set_transient_for(parent)
    self.dialog.set_modal(True)

    self.dialog.set_program_name("Nutter Web Browser")
    self.dialog.set_version("0.2")
    self.dialog.set_comments(
      random.choice(
        [
          "A Lightweight Web Browser Based on the WebKit Engine.",
          "I have no idea why i picked the name Nutter.",
          "Bust The Web!",
        ]
      )
    )
    self.dialog.set_website(
      "https://github.com/Ebrahim-git/Nutter"
    )
    self.dialog.set_website_label("Source Code & More")

    self.dialog.set_license_type(Gtk.License.GPL_2_0)

    self.dialog.set_logo_icon_name("nutter-browser")

  def show(self) -> None:
    self.dialog.run()
    self.dialog.destroy()
