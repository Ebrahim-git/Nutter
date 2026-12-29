project(
    'nutter',
    version: '0.1',
    meson_version: '>=1.3.0'
)

fs = import('fs')

# Locate the project's build-only Python environment.
venv_python_path = join_paths(
    meson.project_source_root(),
    'venv-build',
    'bin',
    'python'
)

venv_python = find_program(venv_python_path, required: true)

# Python source files.
nutter_sources = files(
    'src/nutter.py',
    'src/Nutter_Downloader.py',
    'src/NutterAboutDialog.py',
    'src/browser_data.py'
)

# Compile Nutter into one executable.
nutter_binary = custom_target(
    'nutter',

    input: nutter_sources,
    output: 'nutter',

    command: [
        venv_python,
        '-m',
        'nuitka',

        '--mode=onefile',
        '--gi-version=Gtk=3.0',
        '--gi-version=WebKit2=4.1',
        '--output-dir=@OUTDIR@',
        '--output-filename=nutter',

        '@INPUT0@'
    ],

    build_by_default: true,
    install: true,
    install_dir: get_option('bindir')
)

# Install the desktop entry.
install_data(
    'nutter.desktop',
    install_dir: join_paths(
        get_option('datadir'),
        'applications'
    )
)

# Install raster application icons.
foreach size : [
    '16x16',
    '22x22',
    '24x24',
    '32x32',
    '48x48',
    '64x64'
]
    install_data(
        'icons/hicolor/' + size + '/apps/nutter-browser.png',
        install_dir: join_paths(
            get_option('datadir'),
            'icons',
            'hicolor',
            size,
            'apps'
        )
    )
endforeach


# Install the license.
install_data(
    'LICENSE',
    install_dir: join_paths(
        get_option('datadir'),
        'licenses',
        'nutter'
    )
)
