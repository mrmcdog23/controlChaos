""" Import shot to Unreal """
import os
import cccore.utils.file_utils as file_utils
from CCPySide import QtWidgets, QtCore, QtGui


class FTrackData:
    """
    Data class for gathering sequence data
    """
    def __init__(self, component):
        self.component = component
        self.component_name = component["name"]
        self.asset_version = component["version"]
        self.asset_version_id = self.asset_version["id"]
        self.version_num = self.asset_version['version']
        self.version_padded = str(self.version_num).zfill(3)
        self.task_name = self.asset_version["task"]["name"]
        self.category = self.asset_version["asset"]['type']['name']
        self.location = file_utils.get_component_path(component)
        self.filename = os.path.basename(self.location)
        self.item_key = f"{self.component_name}_{self.task_name}"


class VersionItem(QtWidgets.QTreeWidgetItem):
    """
    Version item that is the parent
    """
    def __init__(self, component_name, task_name):
        super().__init__()
        self.task_to_latest = dict()
        self.setText(0, component_name)
        self.setText(1, task_name)
        self.setCheckState(0, QtCore.Qt.Checked)
        self.cmb_versions = QtWidgets.QComboBox()

    def update_data(self, ftdata):
        # type: (FTrackData) -> None
        """
        Update the version to data dictionary

        Args:
            ftdata: The selected item data
        """
        self.version_padded = ftdata.version_padded
        self.task_to_latest[self.version_padded] = ftdata

    @property
    def version_numbers(self):
        # type: () -> list[str]
        """ Sort all the versions and return in reverse """
        version_nums = list(self.task_to_latest.keys())
        version_nums.sort()
        version_nums.reverse()
        return version_nums

    @property
    def component_path(self):
        # type: () -> str
        """ Path of the component """
        selected_version = self.cmb_versions.currentText()
        ftdata = self.task_to_latest[selected_version]
        return ftdata.location

    @property
    def asset_version_id(self):
        # type: () -> str
        """ Current ftrack asset id """
        selected_version = self.cmb_versions.currentText()
        ftdata = self.task_to_latest[selected_version]
        return ftdata.asset_version_id

