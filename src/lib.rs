use pyo3::prelude::*;
use std::ffi::CString;

const EMBEDDED_INDEX_PY: &str = include_str!("index.py");

/// Free-threaded Python 3.14t native extension module (`index.pyd` / `index.so`).
/// Executes the embedded Python extension module directly into `index.__dict__`
/// so `activate(context, obox)` and `deactivate()` are exported as native module attributes.
#[pymodule(gil_used = false)]
fn index(py: Python<'_>, m: &Bound<'_, PyModule>) -> PyResult<()> {
    let c_src = CString::new(EMBEDDED_INDEX_PY).map_err(|e| {
        pyo3::exceptions::PyRuntimeError::new_err(format!("Embedded Python source NUL error: {e}"))
    })?;
    let dict = m.dict();
    py.run(c_src.as_c_str(), Some(&dict), None)?;
    Ok(())
}
