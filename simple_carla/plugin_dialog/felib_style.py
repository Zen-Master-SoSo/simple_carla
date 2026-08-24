#  simple_carla/simple_carla/plugin_dialog/felib_style.py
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
import sys, os
from simple_carla import carla_binaries_path
from carla_frontend import CarlaFrontendLib
from carla_shared import DLL_EXTENSION
from resources_rc import qCleanupResources


class CarlaPluginDialog():
	"""
	Wrapper for Carla's native plugin selection dialog.
	This is a singleton class. You may call the constructor repatedly, and it will
	use the same instance for the life of the program.
	"""
	_instance = None
	_carla_felib = None

	def __new__(cls, parent):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
		return cls._instance

	def __init__(self, parent):
		if self._carla_felib is None:
			felib_path = os.path.join(carla_binaries_path, 'libcarla_frontend.so')
			self._carla_felib = CarlaFrontendLib(felib_path)
			self._plugin_list_dialog = self._carla_felib.createPluginListDialog(parent, {
				'showPluginBridges': False,
				'showWineBridges': False,
				'useSystemIcons': False,
				'wineAutoPrefix': '',
				'wineExecutable': '',
				'wineFallbackPrefix': ''
			})

	def exec_dialog(self):
		"""
		Displays the plugin dialog.
		Returns a dict which may be used as a "plugin_def".
		"""
		return self._carla_felib.execPluginListDialog(self._plugin_list_dialog)



#  end simple_carla/simple_carla/plugin_dialog/felib_style.py
