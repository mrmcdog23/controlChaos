""" Maya specific progress page """
import re
import os
import shutil
from typing import Optional
from ccgeneral.wizard.pages.progress_page import ProgressPage
import cccore.utils.file_utils as file_utils


MAYA_VERSION = "2025"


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

        user_profile = os.environ["USERPROFILE"]
        pipeline_root = os.environ["PIPELINE_ROOT"]
        current_python = os.environ["PYTHONPATH"]

        # add maya to the python paths
        maya_site_packages = f"C:/Program Files/Autodesk/Maya{MAYA_VERSION}/Python/Lib/site-packages"
        site_packages = f"{user_profile}/Documents/Code/virtual_env/python311_nopyside/Lib/site-packages"
        maya_pipeline = f"{pipeline_root}/maya/python"
        python_path = ";".join([maya_site_packages, current_python, site_packages, maya_pipeline])

        os.environ["PYTHONPATH"] = python_path
        os.environ["MAYA_MODULE_PATH"] = "C:/Users/joele/Documents/maya/modules"

        # store the current app version then use the maya version
        ue_app_version = os.environ.get("APP_VERSION")
        os.environ["APP_VERSION"] = MAYA_VERSION

        # run the fbx clean up process
        metahuman_exporter = self.project_data.get_relative_path(
            "maya/python/ccmaya/wizard/exporter/metahuman_exporter.py")

        self.progress_wdg.start_maya_process(
            [metahuman_exporter, temp_json_path], output_path=output_path)
        # switch back to the original version
        os.environ["APP_VERSION"] = ue_app_version
        os.environ["PYTHONPATH"] = current_python
