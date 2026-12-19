""" Import shot to Unreal """
import os
import cccore.base_ui as base_ui
import cccore.utils.file_utils as file_utils
import cccore.utils.cc_logging as cc_logging
import ccftrack.shot as shot
import ccftrack.asset as asset
import ccftrack.asset_version as ft_version
import ccftrack.query as query
from CCPySide import QtWidgets, QtCore, QtGui
from ccgeneral.widgets.tree_widget import CCTreeWidget
import cccore.core_constants as core_constants
import ccgeneral.shot.master_loader.shot_item as shot_item


class BaseMasterShotLoader(base_ui.WidgetBase):
    title = "Import Shot"
    window_icon = "shot"
    control_chaos_ss = "../../css/ue_stylesheet.css"
    SUPPORTED_EXT = [".fbx"]
    widget_to_icon = {
        "btn_collapse": "collapse",
        "btn_expand": "expand"
    }
    def __init__(self, parent):
        super().__init__(parent=parent)
        self.ui_settings = QtCore.QSettings('controlChaos', 'ue_load_shot')
        self.ftshot = shot.FtShot()
        self.ftasset = asset.FtAsset(session=self.ftshot.session)
        self.ftver = ft_version.FtAssetVersion(session=self.ftshot.session)
        self.ftquery = query.FtQuery(session=self.ftshot.session)
        self.logger = cc_logging.cc_logger()
        self.ctx = None

        self.data = dict()
        self.av_to_metadata = dict()
        self.component_item = dict()
        self.task_items = list()

        self.create_layout()
        self.populate_sequences()
        self.populate_shots()
        self.update_shot_data()
        self.connect_signals()
        self.setMinimumWidth(700)

    @property
    def start_frame(self):
        # type: () -> int
        """ The start frame in the ui """
        return self.sb_start_frame.value()

    @property
    def end_frame(self):
        # type: () -> int
        """ The end frame in the ui """
        return self.sb_end_frame.value()

    def create_layout(self):
        """
        Create the layout for the ui
        """
        self.tw_components = CCTreeWidget(["Asset Name", "Task Name", "Version"])
        self.tw_components.set_column_widths([450, 100])
        self.lyt_components_tree.addWidget(self.tw_components)

    def connect_signals(self):
        """
        Connect the signals to the widgets
        """
        self.btn_collapse.clicked.connect(self.collapse_items)
        self.btn_expand.clicked.connect(self.expand_items)
        self.cmb_sequence.currentIndexChanged.connect(self.populate_shots)
        self.cmb_shot.currentIndexChanged.connect(self.update_shot_data)
        self.chk_show_latest.clicked.connect(self.show_latest)
        self.btn_import_files.clicked.connect(self.import_files)

    def expand_items(self):
        """
        Expand all items
        """
        for item in list(self.component_item.values()):
            item.setExpanded(True)

    def collapse_items(self):
        """
        Collapse all items
        """
        for item in list(self.component_item.values()):
            item.setExpanded(False)

    def populate_sequences(self):
        self.cmb_sequence.addItems(self.ftshot.sequence_names)

    def populate_shots(self):
        self.ftshot.sequence_name = self.cmb_sequence.currentText()
        self.cmb_shot.blockSignals(True)
        self.cmb_shot.clear()
        self.cmb_shot.addItems(self.ftshot.shot_names)
        self.cmb_shot.blockSignals(False)
        self.update_shot_data()

    def update_shot_data(self):
        self.populate_components()
        self.set_frame_range()
        self.show_latest()

    def populate_components(self):
        """
        Update the version list based on the asset selection
        """
        self.tw_components.clear()

        self.component_item = dict()
        self.task_items = list()

        sequence_name = self.cmb_sequence.currentText()
        shot_name = self.cmb_shot.currentText()
        shot_id = self.ftshot.get_shot_id(sequence_name, shot_name)

        added_paths = list()
        components = self.ftquery.get_shot_component_data(shot_id)

        self.av_to_metadata = dict()
        for component in components:
            asset_version_id = component["version"]["id"]
            component_path = file_utils.get_component_path(component)

            # if it is the metadata add it to the dictionary
            is_metadata = component["name"] == "metadata"
            if is_metadata and os.path.exists(component_path) and component_path.endswith(".json"):
                self.av_to_metadata[asset_version_id] = component_path
                continue

            ext_tuple = tuple(self.SUPPORTED_EXT)
            if not component_path.endswith(ext_tuple):
                continue

            # remove any duplicates
            if component_path in added_paths:
                continue
            added_paths.append(component_path)

            component_name = component["name"]
            if component_name in self.component_item:
                item = self.component_item[component_name]
            else:
                # add the root to the tree
                item = shot_item.ComponentItem(component_name)
                self.tw_components.addTopLevelItem(item)
                self.component_item[component_name] = item

            extension = file_utils.get_extension(component_path)
            icon_name = core_constants.EXT_TO_IMAGE.get(extension, extension)
            icon_path = self.get_icon_path(icon_name)
            task_item = shot_item.TaskItem(
                component, icon_path, False, asset_version_id, component_path)
            self.task_items.append(task_item)

            ftdata = task_item.ftdata
            item.addChild(task_item)
            item.add_version(ftdata.task_name, ftdata.version_num)
            item.setExpanded(True)
        self.tw_components.sortItems(2, QtCore.Qt.DescendingOrder)

    def set_frame_range(self):
        # set the frame range from the data
        self.ftshot.shot_name = self.cmb_shot.currentText()
        self.sb_start_frame.setValue(self.ftshot.start)
        self.sb_end_frame.setValue(self.ftshot.end)

    def show_latest(self):
        show_latest = self.chk_show_latest.isChecked()
        for index in range(self.tw_components.topLevelItemCount()):
            item = self.tw_components.topLevelItem(index)

            for child_index in range(0, item.childCount()):
                task_item = item.child(child_index)

                is_latest_item = child_index == 0
                if is_latest_item:
                    task_item.setCheckState(0, QtCore.Qt.Checked)
                else:
                    task_item.setCheckState(0, QtCore.Qt.Unchecked)

                if not show_latest:
                    set_hidden = False
                else:
                    set_hidden = not is_latest_item
                task_item.setHidden(set_hidden)

    def import_files(self):
        pass


def main():
    """
    Launch the maya multi playblast
    """
    import ccmaya.utils.maya_utils as maya_utils
    maya_utils.launch_maya_win(BaseMasterShotLoader)
