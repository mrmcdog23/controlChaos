""" Create custom menu for Control Chaos tools """
import unreal as ue


def create_submenu(menu, label):
    # type: (ue.ToolMenuEntry, str) -> ue.ToolMenuEntry
    """
    Create a sub menu item

    Args:
        menu: The parent menu to add to
        label: Text for the sub menu

    Returns:
        New sub menu
    """
    return menu.add_sub_menu(menu.get_name(), label, label, label)


def add_separator(menu):
    """
    Create a separator to the menu

    Args:
        menu (ue.ToolMenuEntry): The parent menu to add to
    """
    separator = ue.ToolMenuEntry(type=ue.MultiBlockType.SEPARATOR)
    menu.add_menu_entry(menu.get_name(), separator)


def create_command(menu, label, command):
    # type: (ue.ToolMenuEntry, str, str) -> None
    """
    Create an item that triggers a command

    Args:
        menu: The parent menu to add to
        label: Text for the item
        command: Python command to run when clicked
    """
    item = ue.ToolMenuEntry(name=label, type=ue.MultiBlockType.MENU_ENTRY)
    item.set_string_command(ue.ToolMenuStringCommandType.PYTHON,
                            custom_type="rrr",
                            string=command
                            )
    item.set_label(label)
    menu.add_menu_entry("Items", item)


def main():
    """
    Build control chaos menu unreal menu
    """
    menus = ue.ToolMenus.get()
    main_menu = menus.find_menu("LevelEditor.MainMenu")
    control_chaos_menu = create_submenu(main_menu, "Control Chaos")

    # asset menu
    asset_menu = create_submenu(control_chaos_menu, "Asset")
    command = "import ccunreal.asset.ue_asset_loader as ue_asset_loader;ue_asset_loader.launch()"
    create_command(asset_menu, "Asset Loader", command)

    # tag unpublished asset
    command = "import ccunreal.asset.tag_asset as tag_asset;tag_asset.main()"
    create_command(asset_menu, "Asset Tagger", command)

    # asset menu
    command = "import ccunreal.wizard.ue_asset_publish_wizard as uapw;uapw.main()"
    create_command(asset_menu, "Asset Publisher", command)

    command = "import ccunreal.wizard.ue_metahuman_publish_wizard as umpw;umpw.main()"
    create_command(asset_menu, "Metahuman Publisher", command)

    # shot creator
    command = "import ccunreal.utils.launch_creators as lc;lc.launch_asset_creator()"
    create_command(asset_menu, "Asset Creator", command)

    # shot menu
    shot_menu = create_submenu(control_chaos_menu, "Shot")
    command = "import ccunreal.shot.import_fbx_cam as ifc;ifc.launch()"
    create_command(shot_menu, "Load FBX Cameras", command)

    command = "import ccunreal.shot.convert_sequence as cseq;cseq.main()"
    create_command(shot_menu, "Convert Level Sequence", command)

    command = "import ccunreal.shot.loader.ue_load_shot_ui as ue_load_shot_ui;ue_load_shot_ui.main()"
    create_command(shot_menu, "Import Unreal Shot", command)

    command = "import ccunreal.shot.loader.ue_master_shot_loader as umsl;umsl.main()"
    create_command(shot_menu, "Master Shot Loader", command)

    command = "import ccunreal.wizard.level_sequence_wizard as lsw;lsw.main()"
    create_command(shot_menu, "Publish Level Sequence", command)

    # shot creator
    command = "import ccunreal.utils.launch_creators as lc;lc.launch_shot_creator()"
    create_command(shot_menu, "Shot Creator", command)

    # lighting menu
    lighting_menu = create_submenu(control_chaos_menu, "Lighting")
    command = "import ccunreal.utils.unreal_utils as uu;uu.create_sky_and_lights()"
    create_command(lighting_menu, "Create Sky and Lights", command)

    # utilities menu
    utilities_menu = create_submenu(control_chaos_menu, "Utilities")
    command = "import ccunreal.utils.project_folders as pf;pf.create_project_folders()"
    create_command(utilities_menu, "Build Project Folders", command)

    add_separator(control_chaos_menu)

    # pipeline menu
    command = "import cccore.utils.file_utils as fu;fu.reload_cc_modules()"
    create_command(control_chaos_menu, "Reload Modules", command)

    # refresh the menus
    menus.refresh_all_widgets()


main()
