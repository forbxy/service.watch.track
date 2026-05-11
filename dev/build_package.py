import fnmatch
import os
import traceback
import xml.etree.ElementTree as ET
import zipfile


EXCLUDE_DIRS = {
    '.git',
    '.github',
    '.idea',
    '.venv',
    '.vscode',
    '__pycache__',
    'dev',
    'dist',
    'tests',
}

EXCLUDE_FILES = [
    '*.pyc',
    '.DS_Store',
    '.gitignore',
]


def get_paths():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    addon_root = os.path.dirname(script_dir)
    addon_xml_path = os.path.join(addon_root, 'addon.xml')
    dist_dir = os.path.join(addon_root, 'dist')
    return addon_root, addon_xml_path, dist_dir


def get_addon_info(addon_xml_path):
    if not os.path.exists(addon_xml_path):
        raise FileNotFoundError(f'addon.xml not found: {addon_xml_path}')

    tree = ET.parse(addon_xml_path)
    root = tree.getroot()
    addon_id = root.get('id')
    version = root.get('version')

    if not addon_id or not version:
        raise ValueError('addon.xml is missing addon id or version')

    return addon_id, version


def should_exclude_file(file_name):
    return any(fnmatch.fnmatch(file_name, pattern) for pattern in EXCLUDE_FILES)


def build_package():
    addon_root, addon_xml_path, dist_dir = get_paths()
    addon_id, version = get_addon_info(addon_xml_path)
    zip_name = f'{addon_id}-{version}.zip'
    zip_path = os.path.join(dist_dir, zip_name)

    os.makedirs(dist_dir, exist_ok=True)

    print(f'Building package for {addon_id} v{version}')
    print(f'Source: {addon_root}')
    print(f'Output: {zip_path}')

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(addon_root):
            dirs[:] = [directory for directory in dirs if directory not in EXCLUDE_DIRS]

            for file_name in files:
                if should_exclude_file(file_name):
                    continue

                file_path = os.path.join(root, file_name)
                rel_path = os.path.relpath(file_path, addon_root)
                arcname = os.path.join(addon_id, rel_path)

                zipf.write(file_path, arcname)
                print(f'  Add: {rel_path}')

    print('Package creation completed successfully.')


if __name__ == '__main__':
    try:
        build_package()
    except Exception:
        print(traceback.format_exc())
        raise