import shutil


def is_latex_available() -> bool:
    return (
        shutil.which("xelatex") is not None
        or shutil.which("pdflatex") is not None
    )


def get_latex_install_url() -> str:
    return "https://miktex.org/download"
