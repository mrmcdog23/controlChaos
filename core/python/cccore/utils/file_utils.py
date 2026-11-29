import os
import sys
import logging
import datetime
import tempfile
import cccore.utils.read_write as read_write
import cccore.core_constants as core_constants


def reload_cc_modules():
    """
    Reload all control chaos modules
    """
    to_remove = list()
    for k, v in sys.modules.items():
        if k.startswith("cc"):
            to_remove.append(k)
    for e in to_remove:
        print(f"Reloading...{e}")
        del sys.modules[e]


def join_file_names(*folder_list):
    # type: (Any) -> str
    """
    Join folder names and create a path from

    Args:
        folder_list: Names of files to join

    Returns:
        folder_path_clean: the joined path of names clean
    """
    if isinstance(folder_list[0], list):
        if not all(isinstance(x, str) for x in folder_list[0]):
            raise TypeError(f"Path list folders are invalid: {folder_list}")
        folder_path = "/".join(folder_list[0])

    elif isinstance(folder_list, tuple):
        if not all(isinstance(x, str) for x in folder_list):
            raise TypeError(f"Path tuple folders are invalid: {folder_list}")
        folder_path = os.path.join(*folder_list)

    else:
        raise Exception(f"Unsupported list type: {folder_list}")

    folder_path_clean = folder_path.replace("\\", "/")
    return folder_path_clean


def get_files_recursively(directory, extensions=None):
    # type: (str, list[str]) -> Optional[list[str]]
    """
    Get all sub files of type recursively

    Args:
        directory: Path of the directory to check
        extensions: File types to file

    Returns:
        list_of_files: List of files found
    """
    list_of_files = list()
    extensions_set = tuple(extensions) if extensions else None
    for root, dirs, files in os.walk(directory):
        for file_name in files:
            if not extensions_set:
                file_path = join_file_names([root, file_name])
                list_of_files.append(file_path)

            elif file_name.endswith(extensions_set):
                file_path = join_file_names([root, file_name])
                list_of_files.append(file_path)
    return list_of_files


def get_file_name(file_path):
    # type: (str) -> str
    """
    Get the file name from the file path.
    e.g. /home/docs/filename.ext will return filename

    Args:
        file_path: The original file path

    Returns:
        file_name: Name of the file with no extension
    """
    basename = os.path.basename(file_path)
    file_name, _ = os.path.splitext(basename)
    if "." in file_name:
        file_name = file_name.split(".")[0]
    return file_name


def read_file(file_path):
    if file_path.endswith(".yml"):
        data = read_write.read_yaml(file_path)
        return data

    if file_path.endswith(".json"):
        data = read_write.read_json(file_path)
        return data

def write_file(file_path, data):
    if file_path.endswith(".json"):
        read_write.write_json(file_path, data)


def create_directories(directory):
    # type: (str) -> None
    """
    Create a directory path if it doesn't exist

    Args:
        directory: Path to the directory to create
    """
    if "." in directory:
        directory = os.path.dirname(directory)
    if not os.path.exists(directory):
        logging.info(f"Creating directory: {directory}")
        os.makedirs(directory, exist_ok=True)


def create_directory(directory):
    # type: (str) -> None
    """
    Create a directory if it doesn't exist

    Args:
        directory: Path to the directory to create
    """
    # if the path is a file name strip to directory path
    if "." in os.path.basename(directory):
        directory = os.path.dirname(directory)

    if not os.path.exists(directory):
        logging.info(f"Creating directory: {directory}")
        os.mkdir(directory)


def temp_file_path(prefix, extension, directory=None):
    # type: (str, str, Optional[str]) -> str
    """
    Get a path to a temp file with a unique name

    Args:
        prefix: File name prefix
        extension: The file type to write
        directory: The directory to write the file to

    Returns:
        temp_path: Path of the temp file
    """
    directory = directory or os.environ["TEMP"]
    today = datetime.datetime.now()
    unique_name = today.strftime("%d%m%Y_%H%M%S")
    file_name = f"{prefix}_{unique_name}.{extension}"
    temp_path = join_file_names(directory, file_name)
    return temp_path


def get_file_date_text(file_path):
    # type: (str) -> str
    """
    Get a file date and time

    Args:
        file_path: Path of the file

    Returns:
        date_text: The data and time format
    """
    def date_value(value):
        # type: (int) -> str
        """ Convert a value to a padded number """
        return str(value).zfill(2)

    # Get the creation and modification datetime of the file
    creation_time = os.path.getctime(file_path)
    dt = datetime.datetime.fromtimestamp(creation_time)
    date_text_fnt = "{year}-{month}-{day}  {hour}:{minute}"
    date_text = date_text_fnt.format(
        year=date_value(dt.year),
        month=date_value(dt.month),
        day=date_value(dt.day),
        hour=date_value(dt.hour),
        minute=date_value(dt.minute)
    )
    return date_text


def get_extension(file_path):
    # type: (str) -> str
    """
    Get the file extension

    Args:
        file_path: Path of the file

    Returns:
        ext: The file extension type
    """
    if file_path.endswith("bgeo.sc"):
        return "bgeo.sc"
    _, extension = os.path.splitext(file_path)
    ext = extension.strip(".")
    return ext


def get_category(ext):
    # type: (str) -> str
    """
    From the file path get publish category

    Args:
        ext: File type extension

    Returns:
        category: Category to publish under
    """
    if ext in core_constants.CACHE_TYPES:
        category = "Cache"
    elif ext in core_constants.SEQUENCE_TYPES:
        category = "Image Sequence"
    else:
        category = "Scene"
    return category


def update_metadata_file(data):
    # type: (dict) -> None
    """
    Update the metadata file if in the data

    Args:
        data: Dictionary of the information to update
    """
    metadata_file_path = data.get("metadata_file_path")
    if not metadata_file_path:
        logging.critical("Key metadata_file_path not found in data")
        return
    logging.info(f"Updating metadata file path: {metadata_file_path}")
    write_file(metadata_file_path, data)


def get_component_path(component):
    # type: (Any) -> str
    """
    From a ftrack component get its clean path

    Args:
        component: Component to get path for

    Returns:
        The clean path of the component
    """
    if not component['component_locations']:
        return str()
    path = component['component_locations'][0]['resource_identifier'].replace("\\", "/")
    return path


def get_temp_file_path(file_name):
    # type: (str) -> str
    """
    Get a temp file path with the file name

    Args:
        file_name: Name of the file to create

    Returns:
        The full file path to create
    """
    return os.path.join(tempfile.gettempdir(), file_name)