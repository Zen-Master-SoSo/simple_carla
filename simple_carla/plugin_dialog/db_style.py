#  simple_carla/simple_carla/plugin_dialog/db_style.py
#
#  Copyright 2026 Leon Dionne <ldionne@dridesign.sh.cn>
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
Provides a means to use Carla's plugin dialog to compile a plugin's
"plugin_def"; a dict containing the values essential for identifying and
loading the plugin.
"""
import logging

from carla_database import PluginDatabaseW
from carla_shared import gCarla
from carla_utils import CarlaUtils

from simple_carla import carla_binaries_path


class CarlaPluginDialog(PluginDatabaseW):
	"""
	Wrapper for Carla's native plugin selection dialog.
	This is a singleton class. You may call the constructor repatedly, and it will
	use the same instance for the life of the program.
	"""
	_instance = None

	def __new__(cls, parent):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
		return cls._instance

	def __init__(self, parent):
		logging.debug('CarlaPluginDialog:__init__')
		from simple_carla import Carla
		if gCarla.utils is None:
			gCarla.utils = CarlaUtils(carla_binaries_path / 'libcarla_utils.so')
		super().__init__(parent, Carla(), True)

	def exec_dialog(self):
		return self.fRetPlugin if super().exec() else None


#  end simple_carla/simple_carla/plugin_dialog/db_style.py
