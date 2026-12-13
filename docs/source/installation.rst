Installation
============

Requirements
------------

========================== ===================================
Component                  Version
========================== ===================================
Python                     3.14 or newer
uv                         installed by ``just install``
just                       1.14 or newer
========================== ===================================

The ``ris-ai-mode`` engine needs PyTorch and micro-sam.
The first run downloads the model checkpoint.
That download needs network access.
The file ``uv.lock`` pins micro-sam 1.8.14 and PyTorch 2.14.1, the versions that the thesis reports.

Install with just
-----------------

.. code-block:: bash

   git clone https://github.com/Tissue-Engineering-BioImaging-Lab/SARIS_-_Scale_Aware_Region_Identification_System.git
   cd SARIS_-_Scale_Aware_Region_Identification_System
   just install

``just install`` installs ``uv`` when it is absent and then runs ``uv sync --all-extras``.

Install without just
--------------------

.. code-block:: bash

   curl -LsSf https://astral.sh/uv/install.sh | sh
   uv sync
   mkdir -p results var/log

Verify the installation
-----------------------

.. code-block:: bash

   uv run python -c "import lib; print('RIS ready')"
   uv run pytest -q

The default pytest configuration excludes the tests marked ``slow``.
Those tests download the real model checkpoint and run real inference.

Docker
------

The ``dockerfile`` directory holds one image for the headless batch tool and one image for the Streamlit web front end.
The file ``docker-compose.yml`` starts both.

.. code-block:: bash

   just docker-build-all
   just deploy

Build this documentation locally
--------------------------------

.. code-block:: bash

   pip install -r docs/requirements.txt
   sphinx-build -W --keep-going -b html docs/source docs/build/html

The GitHub workflow ``Sphinx Docs to Pages`` runs the same command.
It starts only by a manual trigger (``workflow_dispatch``).
