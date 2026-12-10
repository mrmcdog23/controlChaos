from ccgeneral.wizard.pages.complete_page import CompletePage
import ccunreal.asset.fbx_asset_import as fbx_asset_import


class MetahumanCompletePage(CompletePage):
    title = "Unreal Metahuman Progress Page"
    subtitle = "Exporting the metahuman asset"

    def __init__(self, parent=None):
        super().__init__(parent)

    def initializePage(self):
        super().initializePage()

        asset_version_id = self.wizard().asset_version_id
        ftver = self.wizard().ftver
        ftver.asset_version_id = asset_version_id
        print (f"importing: {asset_version_id}")
        for name, component_path in ftver.get_component_path_dict().items():
            # import fbx asset
            print (name, component_path)
            if component_path.endswith(".fbx"):
                importer = fbx_asset_import.FBXAssetImport(
                    component_path, ftver, True)
                importer.import_asset()
