Parallel batch execution
========================

Source: ``lib/processing/process_images_parallel.py`` and ``process_image_worker.py``

What is this method
-------------------

``process_images_parallel`` runs the engine on a list of images in several processes.
The GUI and the web front end and ``run_batch.py`` call it.

What is this method used for
----------------------------

A dataset has many images.
One process per image uses the cores of the machine.

How to use this method
----------------------

.. code-block:: python

   from lib.processing.process_images_parallel import process_images_parallel

   summary = process_images_parallel(
     image_list_ = ["input/a.tif", "input/b.tif"],
     params_ = {"criteria": "classic-contrast", "window_scale": 0.25,
                "number_samples": 5, "rank": "highest", "saris_mode": "classic"},
     output_path_ = "results/",
   )
   print(summary["processed"], summary["errors"], summary["aborted"])

The parameter dictionary must be picklable.
The optional arguments are ``progress_callback_`` and ``percent_threads_`` and ``should_abort_``.

How to interpret the results
----------------------------

The function returns a dictionary:

``processed``
   Number of finished images including images with errors.

``errors``
   List of ``(file, message)`` for images whose worker raised an exception.

``aborted``
   ``True`` when ``should_abort_`` stopped the batch.

An empty ``errors`` list does not prove that every image produced output.
The engine wrappers swallow most exceptions (see :ref:`P16 <pitfall-p16>`).
Count the result files.

The logic in simple terms
-------------------------

1. Start a pool of worker processes.
2. Give each worker one image.
3. Tell each worker to use one thread for its linear algebra so that the workers do not compete.
4. Collect the answers as workers finish.
5. Report progress after each answer.

A conceptual example
--------------------

A lab has 8 cores and 100 images.
The method starts 6 workers.
Each worker takes an image and processes it from start to end.
When a worker finishes it takes the next image.
A worker that crashes costs one image and the batch continues.

The algorithms
--------------

The pool is a ``concurrent.futures.ProcessPoolExecutor`` with :math:`\max(1, \lfloor 0.75 \cdot n_{\mathrm{cores}} \rfloor)` workers.
Each worker sets ``OMP_NUM_THREADS`` and four related variables to 1 at start.
It runs the engine inside ``threadpoolctl.threadpool_limits(1)``.
Without the limit each process could start a BLAS thread pool sized to all cores.
Results arrive through ``as_completed``.
The abort callback is polled between completions.
The abort cancels pending futures.
A task that already runs continues to its end.

``lib.ai_mode`` is imported inside the worker and only for AI mode.
Classic runs never load PyTorch.

If this method fails
--------------------

* Run ``calculate_auto_roi`` in a plain loop to see exceptions.
* Lower ``percent_threads_`` when memory runs out (AI mode).
* Use ``cli.py`` with ``parallel = False`` for a serial run.

References
----------

No external reference.
Python standard library ``concurrent.futures`` and ``threadpoolctl``.

Further reading and see also
----------------------------

* :doc:`outputs` and :doc:`ai_segmentation`.
* Docker files in ``dockerfile`` for batch runs on a server.

Troubleshooting
---------------

* :ref:`P16 <pitfall-p16>` Errors are swallowed and the worker reports success.
* :ref:`P23 <pitfall-p23>` AI mode multiplies model memory by the worker count.
* :ref:`P26 <pitfall-p26>` The worker fraction differs between ``cli.py`` and the rest.
* :ref:`P07 <pitfall-p07>` The ``random`` rank is not reproducible.
