"""Analysis utilities that read the model but are not part of any planner.

`certificate` holds the affine optimality-invariance certificate: the cost under
the history model is affine in the repeat penalty `k`, so route-switching has a
closed form and a two-endpoint certificate can prove invariance over a `k`-range.
"""
