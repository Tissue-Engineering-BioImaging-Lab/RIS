Greedy non-overlapping selection
================================

Source: ``lib/auto_roi/remove_correlated_roi.py``

What is this method
-------------------

``remove_correlated_roi`` picks up to :math:`K` windows from the scored candidates.
It takes the best candidate first and removes every candidate that overlaps a pick.
The name suggests a correlation test.
The function does not compute a correlation.

What is this method used for
----------------------------

The scoring stage produces thousands of candidates that overlap heavily.
The selection stage reduces them to a short list of independent windows.

How to use this method
----------------------

The user sets ``rank`` and ``number_samples``.

* ``highest`` takes the largest scores first.
* ``lowest`` takes the smallest scores first.
* ``random`` takes the candidates in random order.

.. code-block:: python

   from lib.auto_roi.remove_correlated_roi import remove_correlated_roi
   chosen = remove_correlated_roi(candidates, "highest", 5)

The input is a dictionary ``{(row, col): [score, window]}``.

How to interpret the results
----------------------------

The result has at most ``number_samples`` entries.
The entries appear in the order of selection.
The first entry has the best rank.
Fewer entries mean that the image has no room for more windows (see :ref:`P14 <pitfall-p14>`).

With ``random`` the result changes from run to run (see :ref:`P07 <pitfall-p07>`).

The logic in simple terms
-------------------------

1. Sort the candidates by score.
2. Take the first candidate.
3. Cross out every candidate that overlaps it.
4. Take the next candidate that is not crossed out.
5. Stop when the list has :math:`K` windows or when no candidate remains.

A conceptual example
--------------------

You have a list of apartments ordered by price.
You want five apartments that do not share a wall.
You take the cheapest apartment.
You cross out its neighbours.
You take the cheapest apartment left and cross out its neighbours.
You repeat until you have five or the list is empty.

The algorithms
--------------

.. code-block:: text

   order candidates:  "highest" -> score descending
                      "lowest"  -> score ascending
                      "random"  -> numpy.random.shuffle
   discarded[*] <- False ; selected <- {}
   for i in order:
       if discarded[i]: continue
       selected <- selected + {i}
       if |selected| = K: stop
       for j after i: if intercept(i, j): discarded[j] <- True

This is greedy non-maximum suppression [Neubeck2006]_ with the overlap test of :doc:`overlap_test` in place of an intersection-over-union threshold.
The greedy rule does not guarantee the best set of :math:`K` windows.
It guarantees the best first pick and a locally best choice at each later step.

The cost is :math:`O(n \log n)` for the sort.
The suppression loop costs between :math:`O(nK)` and :math:`O(n^2)`.

An unknown ``rank`` raises ``ValueError``.

If this method fails
--------------------

* An empty candidate set raises ``AssertionError`` (see :ref:`P13 <pitfall-p13>`).
  Lower the window scale or check the image.
* Use ``ris-ai-mode`` to place windows on objects.
* Set the NumPy seed before the call when ``random`` must repeat.

References
----------

[Neubeck2006]_

Further reading and see also
----------------------------

* :doc:`overlap_test` and :doc:`sliding_window`.
* :doc:`pearson_correlation` and :doc:`fft_correlation` implement correlation tests that this function does not call.

Troubleshooting
---------------

* :ref:`P07 <pitfall-p07>` The ``random`` rank is not reproducible.
* :ref:`P13 <pitfall-p13>` Images without a passing window fail with an assertion.
* :ref:`P14 <pitfall-p14>` ``number_samples`` is an upper bound.
* :ref:`P18 <pitfall-p18>` The overlap test rejects windows that only touch.
