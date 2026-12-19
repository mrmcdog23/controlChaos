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
        self.task_name = self.asset_version["task"]["name"]
        self.category = self.asset_version["asset"]['type']['name']
        self.location = file_utils.get_component_path(component)
        self.filename = os.path.basename(self.location)


class TaskItem(QtWidgets.QTreeWidgetItem):
    """
    The task item tree widget
    """
    FILENAME_INDEX = 0

    def __init__(self, component, icon_path, exists, asset_version_id, component_path):
        # type: (Any, str, bool) -> None
        """
        Args:
            component: The ftrack component
            icon_path: Path of the icon
            exists: True if it already exists in the scene
        """
        super().__init__()
        self.ftdata = FTrackData(component)
        self.exists = exists
        self.asset_version_id = asset_version_id
        self.component_path = component_path
        item_colour = QtGui.QColor("#7fff00")

        version_padded = str(self.ftdata.version_num).zfill(3)
        version_str = f"v{version_padded}"
        # populate column the information
        info = [self.ftdata.filename,
                self.ftdata.task_name,
                version_str
                ]
        for index, text in enumerate(info):
            self.setText(index, str(text))
            #if not exists:
            #    self.setForeground(index, item_colour)

        # check the icon and checked
        self.setIcon(self.FILENAME_INDEX, QtGui.QIcon(icon_path))
        self.setCheckState(self.FILENAME_INDEX, QtCore.Qt.Unchecked)


class ComponentItem(QtWidgets.QTreeWidgetItem):
    """
    Component item that is the parent
    """
    def __init__(self, component_name):
        super().__init__()
        self.task_to_latest = dict()
        self.setText(0, component_name)

    def add_version(self, task_name, version):
        # type: (str, int) -> None
        """
        Add the version number to the task name list

        Args:
            task_name: Name of the version task
            version: The version number to add
        """
        versions = self.task_to_latest.get(task_name, list())
        versions.append(version)
        versions.sort()
        self.task_to_latest[task_name] = versions
