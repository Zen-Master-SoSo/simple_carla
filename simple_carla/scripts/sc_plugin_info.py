#  simple_carla/scripts/sc_plugin_info.py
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
Allows the user to select a plugin using Carla's plugin dialog and display a
bunch of info about the plugin in a human -readable format.
"""
import sys, argparse, logging
from PyQt5.QtCore import Qt, pyqtSlot, QTimer
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (QApplication, QDialog, QShortcut, QTabWidget,
	QComboBox, QFrame, QStackedWidget, QTableWidget, QTableWidgetItem, QPushButton, QVBoxLayout)
from qt_extras import DevilBox
from simple_carla import CarlaPluginDialog, EngineInitFailure
from simple_carla.qt import CarlaQt, QtPlugin, Plugin


class PluginInfoDialog(QDialog):
	"""
	Window used for displaying info.
	"""

	def __init__(self):
		super().__init__()
		shortcut = QShortcut(QKeySequence('Ctrl+Q'), self)
		shortcut.activated.connect(self.close)
		shortcut = QShortcut(QKeySequence('Esc'), self)
		shortcut.activated.connect(self.close)
		self.tabs = QTabWidget(self)
		self.basic_info = create_table(self)
		self.tabs.addTab(self.basic_info, 'Basic Info')
		self.input_parameters = ParametersTab(self)
		self.tabs.addTab(self.input_parameters, 'Input parameters')
		self.output_parameters = ParametersTab(self)
		self.tabs.addTab(self.output_parameters, 'Output parameters')
		self.pb = QPushButton('Select another plugin', self)
		self.pb.setEnabled(False)
		self.pb.clicked.connect(self.slot_pb_clicked)
		lo = QVBoxLayout()
		lo.addWidget(self.tabs)
		lo.addWidget(self.pb)
		self.setLayout(lo)
		self.resize(600, 520)
		self.carla = CarlaQt('plugin_info')
		self.carla.sig_engine_started.connect(self.slot_engine_started)
		self.carla.engine_init()

	@pyqtSlot(int, int, int, int, float, str)
	def slot_engine_started(self, *_):
		logging.debug('======= Engine started ======== ')
		self.pb.setEnabled(True)
		self.slot_pb_clicked()

	@pyqtSlot()
	def slot_pb_clicked(self):
		if plugin_def := CarlaPluginDialog(self).exec_dialog():
			plugin = QtPlugin(plugin_def)
			plugin.sig_ready.connect(self.plugin_ready, type = Qt.QueuedConnection)
			plugin.add_to_carla()

	@pyqtSlot(Plugin)
	def plugin_ready(self, plugin):
		logging.debug('Received sig_ready from %s', plugin)
		self.basic_info.clear()
		self.basic_info.setRowCount(11)
		for row, tup in enumerate([
			('Plugin Name',          plugin.original_plugin_name),
			('Audio Inputs',         plugin.audio_in_count),
			('Audio Outputs',        plugin.audio_out_count),
			('MIDI Inputs',          plugin.midi_in_count),
			('MIDI Outputs',         plugin.midi_out_count),
			('Input Parameters',     plugin.input_parameter_count),
			('Output Parameters',    plugin.output_parameter_count),
			('Maker',                plugin.maker),
			('Category',             plugin.category),
			('Label',                plugin.label),
			('Filename',             plugin.filename)
		]):
			self.basic_info.setItem(row, 0, QTableWidgetItem(tup[0]))
			self.basic_info.setItem(row, 1, QTableWidgetItem(str(tup[1])))
		self.basic_info.resizeColumnsToContents()
		params = plugin.input_parameters()
		self.tabs.setTabText(1, f'Input Parameters ({len(params)})')
		self.input_parameters.fill_params(params)
		params = plugin.output_parameters()
		self.tabs.setTabText(2, f'Output Parameters ({len(params)})')
		self.output_parameters.fill_params(params)
		self.setWindowTitle(plugin.original_plugin_name)

	def closeEvent(self, _):
		self.carla.delete()


class ParametersTab(QFrame):
	"""
	Displays the input or parameters
	"""

	def __init__(self, parent):
		super().__init__(parent)
		self.combo = QComboBox(self)
		self.stack = QStackedWidget(self)
		self.stack.setLayout(QVBoxLayout())
		lo = QVBoxLayout()
		lo.setContentsMargins(0, 0, 0, 0)
		lo.setSpacing(2)
		lo.addWidget(self.combo)
		lo.addWidget(self.stack)
		self.setLayout(lo)
		self.combo.currentIndexChanged.connect(self.stack.setCurrentIndex)

	def fill_params(self, params):
		self.combo.clear()
		while self.stack.count() > 0:
			self.stack.removeWidget(self.stack.widget(0))
		for param in params:
			table = create_table(self.stack)
			table.setRowCount(17)
			row = 0
			param.type_name = 'Boolean' if param.is_boolean \
				else 'Integer' if param.is_integer \
				else 'Float'
			for label, att in [
				('Parameter:           ', 'name'),
				('Symbol:              ', 'symbol'),
				('Comment:             ', 'comment'),
				('Group Name:          ', 'groupName'),
				('Unit:                ', 'unit'),
				('Enabled:             ', 'is_enabled'),
				('Type:                ', 'type_name'),
				('Min:                 ', 'min'),
				('Max:                 ', 'max'),
				('Step:                ', 'step'),
				('Automatable:         ', 'is_automatable'),
				('Read only:           ', 'is_read_only'),
				('Uses samplerate:     ', 'uses_samplerate'),
				('Uses scalepoints:    ', 'uses_scalepoints'),
				('Scale point count:   ', 'scalePointCount'),
				('Uses custom text:    ', 'uses_custom_text'),
				('Can be CV controlled:', 'can_be_cv_controlled')
			]:
				try:
					value = getattr(param, att)
				except AttributeError:
					value = '[error]'
				table.setItem(row, 0, QTableWidgetItem(label))
				table.setItem(row, 1, QTableWidgetItem(str(value)))
				row += 1
			table.resizeColumnsToContents()
			self.stack.addWidget(table)
			self.combo.addItem(param.name)


def create_table(parent):
	table = QTableWidget(parent)
	table.setColumnCount(2)
	table.setHorizontalHeaderLabels(['Property', 'Value'])
	table.verticalHeader().setVisible(False)
	table.verticalHeader().setDefaultSectionSize(21)
	return table


def main():
	p = argparse.ArgumentParser()
	p.epilog = __doc__
	p.add_argument("--verbose", "-v", action = "store_true",
		help = "Show detailed debug information")
	options = p.parse_args()
	logging.basicConfig(
		level = logging.DEBUG if options.verbose else logging.ERROR,
		format = "[%(filename)24s:%(lineno)-4d] %(levelname)-8s %(message)s"
	)
	app = QApplication([])
	try:
		dialog = PluginInfoDialog()
	except EngineInitFailure as e:
		DevilBox(f'<h2>{e.args[0]}</h2><p>Possible reason:<br/>{e.args[1]}</p>' \
			if e.args[1] else e.args[0])
		return 1
	else:
		dialog.show()
		return app.exec()


if __name__ == "__main__":
	sys.exit(main() or 0)


#  end simple_carla/scripts/sc_plugin_info.py
