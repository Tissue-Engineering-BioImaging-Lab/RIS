# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
project = "SARIS - Scale-Aware Region Identification System"
copyright = "2025, Guilherme Contesini dos Santos"
author = "Guilherme Contesini dos Santos"
release = "0.1.0"

# -- General configuration ---------------------------------------------------
extensions = [
  "sphinx.ext.mathjax",
  "sphinx.ext.githubpages",
]
templates_path = ["_templates"]
exclude_patterns = []
numfig = True
nitpicky = True

# -- Options for HTML output -------------------------------------------------
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_logo = "_static/contesini_logo.ico"
html_theme_options = {
  "navigation_depth": 3,
  "collapse_navigation": False,
}
