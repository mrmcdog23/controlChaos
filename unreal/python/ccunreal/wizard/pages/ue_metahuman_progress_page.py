""" Maya specific progress page """
import re
import os
import shutil
from typing import Optional
from ccgeneral.wizard.pages.progress_page import ProgressPage
import cccore.utils.file_utils as file_utils


class UEMetahumanProgressPage(ProgressPage):
    title = "Unreal Metahuman Progress Page"
    subtitle = "Exporting the metahuman asset"

    def __init__(self, parent=None):
        super().__init__(parent)

    def batch_export(self):
        """
        Run the batch export task
        """
        # build the relevant temp file paths
        temp_json_path = file_utils.temp_file_path("asset_export", "json")
        output_path = temp_json_path.replace(".json", ".txt")

        file_utils.write_file(temp_json_path, self.data)

        # add maya to the python paths
        site_packages = "C:/Program Files/Autodesk/Maya2025/Python/Lib/site-packages;C:/Users/joele/Documents/Code/virtual_env/python311_nopyside/Lib/site-packages"
        pipeline_root = os.environ["PIPELINE_ROOT"]
        current_python = os.environ["PYTHONPATH"]
        os.environ["PYTHONPATH"] = f"{site_packages};{current_python};{pipeline_root}/maya/python;"

        os.environ["MAYA_MODULE_PATH"] = "C:/Users/joele/Documents/maya/modules"

        # store the current app version then use the maya version
        ue_app_version = os.environ.get("APP_VERSION")
        os.environ["APP_VERSION"] = "2025"

        # run the fbx clean up process
        metahuman_exporter = self.project_data.get_relative_path(
            "maya/python/ccmaya/wizard/exporter/metahuman_exporter.py")

        self.progress_wdg.start_maya_process(
            [metahuman_exporter, temp_json_path], output_path=output_path)

        # switch back to the original version
        os.environ["APP_VERSION"] = ue_app_version
        os.environ["PYTHONPATH"] = current_python