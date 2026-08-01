try:
    import fitz  # pymupdf
    print("pymupdf", fitz.__doc__[:30])
    print("PYMUPDF_OK")
except Exception as e:
    print("PYMUPDF_FAIL", type(e).__name__, e)
