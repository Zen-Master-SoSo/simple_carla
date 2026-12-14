#  simple_carla/scripts/sc_plugin_def.py
#
#  Copyright 2025 Leon Dionne <ldionne@dridesign.sh.cn>
#
#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#
"""
Allows the user to select a plugin using Carla's plugin dialog and writes it's
plugin_def usable by simple_carla.Plugin to STDOUT.
"""
import argparse
import logging

from PyQt5.QtWidgets import QApplication, QDialog
from repr_soso import Repr

from simple_carla import PLUGIN_ESSENTIALS, CarlaPluginDialog


def main():
	p = argparse.ArgumentParser()
	p.epilog = __doc__
	p.add_argument("--full", "-f", action = "store_true",
		help = "Spit out the full plugin definition.")
	p.add_argument("--verbose", "-v", action = "store_true",
		help = "Show detailed debug information")
	options = p.parse_args()
	logging.basicConfig(
		level = logging.DEBUG if options.verbose else logging.ERROR,
		format = "[%(filename)24s:%(lineno)-4d] %(levelname)-8s %(message)s"
	)
	_ = QApplication([])
	dummy_dialog = QDialog()
	plugin_dialog = CarlaPluginDialog(dummy_dialog)
	plugin_def = plugin_dialog.exec_dialog()
	if plugin_def is not None:
		if options.full:
			Repr(plugin_def).print()
		else:
			Repr({ k:plugin_def[k] for k in PLUGIN_ESSENTIALS }).print()
	# Do not call app.exec() here - it will cause the program to hang (MainWindow not shown).


if __name__ == "__main__":
	main()


#  end simple_carla/scripts/sc_plugin_def.py
