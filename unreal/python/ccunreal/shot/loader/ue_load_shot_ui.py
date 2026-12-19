""" Import shot to Unreal """
import os
import unreal as ue
import cccore.file_env.context as context
import ccunreal.utils.unreal_utils as unreal_utils
import ccunreal.utils.cc_wrap as cc_wrap
import ccunreal.shot.loader.import_all_usd as import_all_usd
import ccunreal.shot.loader.ue_load_shot as ue_load_shot
import ccunreal.shot.loader.wdg_import_shot as wdg_import_shot
import ccunreal.unreal_constants as unreal_constants
from CCPySide import QtWidgets, QtCore
import ccgeneral.shot.load_shot_ui as load_shot_ui


class UELoadShotUI(load_shot_ui.LoadShotUI):
    title = "Import Unreal Shot"
    ignore_types = ["ma"]

    def __init__(self, parent):
        super().__init__(parent=parent)

        self.wdg_ue_import_shot = wdg_import_shot.UEWidgetImportShot(self)
        self.ue_wdg_layout.addWidget(self.wdg_ue_import_shot)

    def load_settings(self):
        """
        Load the settings to create the context
        """
        overrides = dict()
        for key in ["sequence_name", "shot_name", "task_name"]:
            overrides[key] = self.ui_settings.value(key)
        self.ctx = context.Context(overrides=overrides)

    def enable_btn(self):
        """
        Enable the new shot button
        """
        if self.rbn_new_shot.isChecked():
            new_name = self.le_new_shot.text()
            self.btn_import_files.setEnabled(bool(new_name))
        else:
            self.btn_import_files.setEnabled(True)

    @property
    def ls_dir(self):
        # type: () -> str
        """ Get the level sequence path """
        ls_dir = ue.Paths.combine([
            unreal_constants.CC_SEQUENCE_DIR,
            self.cmb_shot.sequence_name,
            self.cmb_shot.shot_name,
        ])
        return ls_dir

    @property
    def version_str(self):
        version = str(self.cmb_shot.version_num).zfill(3)
        return f"v{version}"

    @property
    def ls_path(self):
        ls_name = f"{self.cmb_shot.sequence_name}_{self.cmb_shot.shot_name}_{self.cmb_shot.task_name}_01"
        return ue.Paths.combine([self.ls_dir, ls_name])

    @property
    def anim_dir(self):
        return ue.Paths.combine([self.ls_dir, "Anim"])

    def closeEvent(self, event):
        for key, value in self.cmb_shot.get_data().items():
            self.ui_settings.setValue(key, value)

    def import_files(self):
        """
        Import cameras into unreal
        """
        # hide or show the usd checkbox and enable options
        if self.all_usd and self.chk_all_usd.isChecked():
            import_all_usd.import_all_usd_as_stage(self.all_usd)
        else:
            additional_data = {
                "level_path": self.wdg_ue_import_shot.level_path,
                "ls_path": self.ls_path,
                "anim_dir": self.anim_dir,
                "start_frame": self.start_frame,
                "end_frame": self.end_frame,
                "fps": self.ftshot.fps,
                "import_only": False
            }
            self.data.update(additional_data)

            ue_load_shot.UELoadShot(self.import_files_list, self.data)
        cc_wrap.notification("Shot successfully built", "shot_built")


def main():
    """
    Launch the unreal shot loader
    """
    unreal_utils.launch_unreal_win(UELoadShotUI)
