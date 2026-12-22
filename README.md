# matplotlib-examples-py

Interactive 8-chart Matplotlib visualization gallery extension for **obox**, compiled to a native **Python 3.14t free-threaded `.pyd`/`.so` module** (`index.pyd` on Windows, `index.so` on macOS/Linux) that invokes `obox.python.matplotlib.render_png(...)` -> `obox_py.pyd`.

## Architecture
`index.html` -> `window.obox.commands.executeCommand('mplExamplesPy.renderChart')` -> `PythonExtensionHost` (`python3.14t`) -> `index.pyd` -> `obox_ext_sdk.python.matplotlib.render_png` -> `obox_py.pyd` (`Matplotlib WebAgg`)
